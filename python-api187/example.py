#! /usr/bin/env python
# -*- coding: utf-8 -*-
# vim:fenc=utf-8

import os, sys

outPath = "test-files"  # Output path for output saving.
apiPath = os.path.join(os.getcwd(), "..\\cpp-Windows-MSVS+Cmake\\x64\\Debug") # Path to API package or Pixet installed
backPath = os.getcwd()

try:
    os.chdir(apiPath)
    os.sys.path.append(apiPath)
except:
    print("Path from the apiPath probably does not exist.")
    print(f"apiPath = '{apiPath}'")
    print("Set the correct path to the API package or to the Pixet program directory (with the pypixet.pyd and it's aux. files)")
    exit()

print("Changed directory to", os.getcwd(), "\nimporting pypixet...")

import pypixet

print("For more examples see https://github.com/advacam/api-examples/tree/main/python-api187")

print("pixet core init...")
pixet = pypixet.start()

os.chdir(backPath)
print("imported-initialized\nChanged directory back to", os.getcwd())

devices = pixet.devices()

if (len(devices) == 0):
    print("No devices found.")
    print("pixet core exit...")
    try:
        pypixet.exit()
        print("pypixet.exit - OK")
    except RuntimeError as exc:
        print("Error:", exc)
    sys.exit(1)

print("Devices found:", len(devices))
for n in range(len(devices)):
    print("  ", n, ":", devices[n].fullName())
dev = devices[0]

try:
    dev.loadFactoryConfig()
    print("dev.loadFactoryConfig - OK")
except pypixet.PixetError as exc:
    print("dev.loadFactoryConfig - Error:", exc.message)
    if exc.code == pypixet.ErrorCode.NOT_FOUND:
        print("  Factory config not found (file and in device).")
        parSet = pixet.params
        fnam = os.path.basename(dev.defaultConfigFileName()).split('/')[-1]
        print(f"  File:'{fnam}' expected in the factory directory:'{parSet.getValue('FactoryDataDirectory')}'")
        print("  Create the 'factory' subdir and copy the factory config files there.")
        print("  Or set the FactoryDir= in the [settings] section of the pixet.ini file")
        print("  Be careful to exact file name.")
    else:
        print("Warning: Factory config could not be loaded for reason other than not found.")

try:
    dev.setOperationMode(pixet.Tpx3OpMode.EVENT_ITOT)
    print("setOperationMode - OK")
except pypixet.PixetError as exc:
    print("setOperationMode - Error:", exc.message)

print("Warning: Data acquired too early after init can contain chip power-on artefacts.")

print("dev.doSimpleAcquisition (5 frames per 1 sec)...")
try:
    dev.doSimpleAcquisition(5, 1, "test-files/test.png")
    print("dev.doSimpleAcquisition - OK")
except pypixet.PixetError as exc:
    print("dev.doSimpleAcquisition - Error:", exc.message)

print("pixet core exit...")
try:
    pypixet.exit()
    print("pypixet.exit - OK")
except RuntimeError as exc:
    print("Error:", exc)
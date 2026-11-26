# pixet/device:
# (c) 2026 Pavel hudecek, Advacam
#
# Example of basic using of
# - doSimpleAcquisition() - measure frames to memory (and file(s))
# - doSimpleIntegralAcquisition() - integrate frames to one and store it in memory (and file)
#
# doSimpleAcquisition(count, time, fileName='')
# doSimpleIntegralAcquisition(count, time, fileName='')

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

print("pixet core init...")
pixet = pypixet.start()

os.chdir(backPath)
print("imported\nChanged directory back to", os.getcwd())

devices = pixet.devices()

chipTypes = ["(unknown 0)", "MXR", "TPX", "MPX3", "TPX3", "TPX2", "MPX4", "TPX4"]
print("Devices list (idx, device name, [chips list], chip type, material):")
for n in range(len(devices)):
    dev = devices[n]
    print("  ", n, ":", dev.fullName(), dev.chipIDs(), chipTypes[dev.chipType()], dev.sensorType(0))

if len(devices)==0 or devices[0].fullName()=="FileDevice 0":
    print("  No devices connected")
    print("Exit pixet...")
    pypixet.exit()
    exit()
    
print("---------------------------------")
print("Device 0 selected")
print()
dev = devices[0]

try:
    dev.loadFactoryConfig()
    print("dev.loadFactoryConfig() - OK")
except pypixet.PixetError as exc:
    print("Warning: Factory config not found or could not be loaded")
    print("  Error:", exc.message)

try:  # device with whole chip operation mode (modify for other than Tpx3)
    # Available Tpx3OpMode options: TOA, TOATOT, EVENT_ITOT
    dev.setOperationMode(pixet.Tpx3OpMode.TOATOT)
    print("setOperationMode - OK")
except pypixet.PixetError:  # device with every pixel OPMs (modify for other than Timepix)
    pixcfg = dev.pixcfg  # Create the pixels configuration object 
    pixcfg.setModeAll(0)  # Timepix pixel mode: 0=TOT (not available as enum in 1.8.6)
    print("pixcfg.setModeAll() - OK")

print("doSimpleAcquisition...")
# doSimpleAcquisition(count, time, fileName='')
try:
    dev.doSimpleAcquisition(5, 0.2)
    print("doSimpleAcquisition() - OK (frames in memory)")
    print("dev.acqFrameCount():", dev.acqFrameCount())
    print("Now are frames in memory, can be used later. Frames are stored to next acquisition start")
    print("See the subframes example to access it.")
    print("For fully online processing can be registered the pixet.PX_EVENT_ACQ_FINISHED callback")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("doSimpleAcquisition...")
try:
    dev.doSimpleAcquisition(5, 0.2, os.path.join(outPath, "doSimpleAcquisition.txt"))
    print("doSimpleAcquisition() - OK")
    print("Frames were saved to files with default saving settings, see the doAdvancedAcquisition example for more options.")
    print("See https://wiki.advacam.cz/wiki/File_types for more information about the file types.")
    print("(Frames also remain in memory)")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("doSimpleIntegralAcquisition...")
# doSimpleIntegralAcquisition(count, time, fileName='')
try:
    dev.doSimpleIntegralAcquisition(5, 0.2, os.path.join(outPath, "doSimpleIntegralAcquisition.txt"))
    print("doSimpleIntegralAcquisition() - OK")
    print("All frames were integrated and saved to one file.\nSee the doAdvancedAcquisition example for more options in doAdvancedIntegralAcquisition.")
    print("(Integrated frame also remain in memory)")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("---------------------------------")
print("Exit pixet...")
try:
    pypixet.exit()
    print("pypixet.exit() - OK")
except RuntimeError as exc:
    print("Error:", exc)
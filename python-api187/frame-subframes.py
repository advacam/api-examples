# pixet/device:
# (c) 2026 Pavel hudecek, Advacam
#
# Example of accessing the subframes, it's data and saving each subframe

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
except:  # device with every pixel OPMs (modify for other than Timepix)
    pixcfg = dev.pixcfg  # Create the pixels configuration object 
    pixcfg.setModeAll(pixet.TpxPixelMode.TOT)  # Timepix pixel mode
    print("pixcfg.setModeAll() - OK")

print("doSimpleAcquisition...")
try:
    dev.doSimpleAcquisition(1, 0.2)
    print("doSimpleAcquisition() - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

frame = dev.lastAcqFrame()
print("frame:", frame)

frameTypes = ["(unknown 0)", "(unknown 1)", "i16", "(unknown 3)", "(unknown 4)", "u32", "(unknown 6)", "u64", "(unknown 8)", "doub"]
print(f"name:'{frame.frameName()}', w*h:{frame.width()}*{frame.height()}, size:{frame.size()}, byteSize:{frame.byteSize()}, dataFormatUID:{frame.dataFormatUID()}, dataFormat:{frame.dataFormat()}, frameType:{frameTypes[frame.frameType()]}")
print("(main frame from devices with subframes normally has no name and data is raw data of all subframes before decoding)")
print()

print("frame.subFrameCount():", frame.subFrameCount(), "--------")
for n, sfr in enumerate(frame.subFrames()):
    print(f"   {n}: name:{sfr.frameName()}, byteSize:{sfr.byteSize()}, dataFormatUID:{sfr.dataFormatUID()}, dataFormat:{sfr.dataFormat()}, frameType:{frameTypes[sfr.frameType()]}")
    sStart = sfr.height()/2 * sfr.width() + sfr.width()/2 - 10
    print(f"   Sample data:", sfr.data()[int(sStart):int(sStart)+20], "...")
    try:
        sfr.save(pixet.data_mgr, os.path.join(outPath, f"subframe_{n}.txt"), pixet.FileType.AUTODETECT, 0)
        print(f"   sfr.save() - OK")
    except pypixet.PixetError as exc:
        print(f"   sfr.save() error: {exc.message}")
 
print("---------------------------------")

print()

print("Exit pixet...")
try:
    pypixet.exit()
    print("pypixet.exit() - OK")
except RuntimeError as exc:
    print("Error:", exc)
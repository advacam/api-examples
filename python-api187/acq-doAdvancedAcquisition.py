# pixet/device:
# (c) 2026 Pavel hudecek, Advacam
#
# Example of basic using of
# - doAdvancedAcquisition() - measure frames to memory (and file(s)) or measure pixels to memory (and file)
# - doAdvancedIntegralAcquisition() - integrate frames to one and store it in memory (and file)
#
# doAdvancedAcquisition(count, time, acqType, acqMode, fileType, fileFlags, fileName)
# doAdvancedIntegralAcquisition(count, time, acqType, acqMode, fileType, fileFlags, fileName)
#
# acqType Acquisition type (frames / test pulses / data-driven) 
#   Examples: pixet.AcqType.FRAMES, AcqType.DATADRIVEN
# acqMode Acquisition mode (normal / triggered / …)
#   Warning: This is not operation mode. Use the dev.setOperationMode method. 
#   Examples: pixet.AcqMode.NORMAL, AcqMode.TRG_HWSTART, …
# fileFlags - Flags - For sparse files (pixet.FrameSaveFlags.SPARSEX / SPARSEXY)
#   Override to using binary data - FrameSaveFlags.BINARY (apply to .pmf for example)
#   Aux files and separating subframes - FrameSaveFlags.NODSC, NOSUBFRAMES, SUBFRAMES_ONEFILE, SUBFRAMES_SAVEMAINFRAME
#   Flags can be ORed if not colliding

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

print("----------------- Frame acquisition examples --------------------")

print("doAdvancedAcquisition...")
# doAdvancedAcquisition(count, time, acqType, acqMode, fileType, fileFlags, fileName)
try:
    dev.doAdvancedAcquisition(
        5, 0.2, pixet.AcqType.FRAMES, pixet.AcqMode.NORMAL,
        pixet.FileType.AUTODETECT, 0, ""
    )
    print("doAdvancedAcquisition() - OK")
    print("dev.acqFrameCount():", dev.acqFrameCount())
    print("Now are frames in memory, can be used later. Frames are stored to next acquisition start")
    print("See the subframes example to access it.")
    print("For fully online processing can be registered the pixels callback events")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("doAdvancedAcquisition...")
try:
    dev.doAdvancedAcquisition(
        5, 0.2, pixet.AcqType.FRAMES, pixet.AcqMode.NORMAL,
        pixet.FileType.AUTODETECT, pixet.SaveFlag.SPARSEX, os.path.join(outPath, "doAdvancedAcquisition.txt")
    )
    print("doAdvancedAcquisition() - OK")
    print("Frames were saved to files with 'sparse-pxIndex' saving settings, see File saving flags for more options.")
    print("See https://wiki.advacam.cz/wiki/File_types#File_saving_flags_summary for more informations.")
    print("(Frames also remain in memory)")
    print("To manage saved frames metadata (dsc file), use callback registered by the dev.registerBeforeSaveDataEvent.")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("doAdvancedIntegralAcquisition...")
# doAdvancedIntegralAcquisition(count, time, acqType, acqMode, fileType, fileFlags, fileName)
try:
    dev.doAdvancedIntegralAcquisition(
        5, 0.2, pixet.AcqType.FRAMES, pixet.AcqMode.NORMAL,
        pixet.FileType.AUTODETECT, pixet.SaveFlag.SPARSEX, os.path.join(outPath, "doAdvancedIntegralAcquisition.txt")
    )
    print("doAdvancedIntegralAcquisition() - OK")
    print("All frames were integrated and saved to one file.")
    print("(Integrated frame also remain in memory)")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("----------------- Data-driven (pixels) acquisition examples --------------------")

if dev.chipType() not in [pixet.ChipType.TPX3, pixet.ChipType.TPX4]:
    print("Data-driven acquisition is not supported for this readout chip type (tpx3/tpx4 only)")
    print("Exit pixet...")
    pypixet.exit()
    exit()

print("Note: Data-driven acquisition has sense only with ToA+ToT operation modes and acqCount=1")
print("doAdvancedAcquisition...")
# doAdvancedAcquisition(count=1, time, acqType, acqMode, fileType, fileFlags, fileName)
try:
    dev.doAdvancedAcquisition(
        1, 2.5, pixet.AcqType.DATADRIVEN, pixet.AcqMode.NORMAL,
        pixet.FileType.AUTODETECT, 0, ""
    )
    print("doAdvancedAcquisition() - OK")
    pixels = dev.lastAcqPixels()
    pxCntTot = pixels.totalPixelCount()
    print("pxCntTot:", pxCntTot, "(no pixels measured now)" if pxCntTot==0 else "")
    print("Pixels were stored in memory, can be used later. Pixels are stored to next acquisition start")
    print("See the pixels example to access it.")
    print("For fully online processing can be registered the pixels callback events")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("doAdvancedAcquisition...")
try:
    dev.doAdvancedAcquisition(
        1, 2.5, pixet.AcqType.DATADRIVEN, pixet.AcqMode.NORMAL,
        pixet.FileType.AUTODETECT, 0, os.path.join(outPath, "doAdvancedAcquisition-datadriven.t3pa")  # t3pa / t3p / (t3r in very special cases)
    )
    print("doAdvancedAcquisition() - OK")
    print("Pixels were saved to file with default saving settings, see File saving flags for more options.")
    print("See https://wiki.advacam.cz/wiki/File_types#Timepix3_specific_data_files for more informations.")
    print("See https://wiki.advacam.cz/wiki/Binary_core_API#Data-driven_special_settings for more data-driven settings.")
    print("(Data-driven saving cannot be combined with online processing from memory)")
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
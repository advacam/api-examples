# pixet/device:
# (c) 2022 Pavel hudecek, Advacam
#
# The dirrectories, configs, using calibration, chips order example
#
# Tested on the MiniPix-Tpx3, MiniPix-Timepix, Widepix-Mpx3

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

import pypixet

print("pixet core init...")
pixet = pypixet.start()

os.chdir(backPath)
print("imported\nChanged directory back to", os.getcwd())

devices = pixet.devices()
print("-----------------------------------------------------------------------------------")

chipTypes = ["(unknown 0)", "MXR", "TPX", "MPX3", "TPX3", "TPX2", "MPX4", "TPX4"]
print("Devices list (idx, device name, [chips list], chip type, material:")
for n in range(len(devices)):
    dev = devices[n]
    print("  ", n, ":", dev.fullName(), dev.chipIDs(), chipTypes[dev.chipType()], dev.sensorType(0))

if len(devices)==0 or devices[0].fullName()=="FileDevice 0":
    print("  No devices connected")
    print("Exit pixet...")
    pypixet.exit()
    exit()
    
    
print()
print("---------------------------------")
print("Device 0 selected")
print()
dev = devices[0]

print("Operation modes management:")
try:# device with whole chip operation mode (modify for other than Tpx3)
    # Available Tpx3OpMode options: TOA, TOATOT, EVENT_ITOT
    dev.setOperationMode(pixet.Tpx3OpMode.TOA)
    print("   This device has common OPM for all and can use the setOperationMode method")
except pypixet.PixetError: # device with every pixel OPMs (modify for other than Timepix)
    pixcfg = dev.pixcfg  # Create the pixels configuration object 
    pixcfg.setModeAll(0)  # Timepix pixel mode: 0=TOT (not available as enum in 1.8.6)
    print("   This device has pixels separately configurable and OPM can be set using the pixcfg property")
print("---------------------------------")
      
parSet = pixet.params  # Get the parameters set object to get the paths and other settings
print("ApplicationDirectory: Full path to the core library:\n  ", parSet.getValue("ApplicationDirectory"))
print()
print("ApplicationDataDirectory: Full path to general data loading/saving:\n  ", parSet.getValue("ApplicationDataDirectory"))
print()
print("FactoryDataDirectory: Full path to the factory data:\n  ", parSet.getValue("FactoryDataDirectory"))
print("   (This directory is used to load the configuration using the device.loadFactoryConfig() method")
print("   or if last saved config not found at startup.")
print("   The installer or user must save the default configuration supplied with the device from the manufacturer here.)")
print("   Note: If the device has internal NVM with default config (Minipix-Tpx3), this directory is not required")
print("   for loadFactoryConfig, but NVM is not used to load default config if last saved not found.")
print()
print("LoggingDirectory: Full path where logs are saved:\n  ", parSet.getValue("LoggingDirectory"))
print("   (If not exist, created automatically at the pixet core start)")
print()
print("ConfigsDirectory: Full path to configs loading/saving:\n  ", parSet.getValue("ConfigsDirectory"))
print("   (When the pypixet.exit() method is used, the Pixet core save actual config here.")
print("   In the future, when the pypixet.start() used, the Pixet core loads this.")
print("   If not exist, and pypixet.exit() method used, the Pixet core create it.)")
print()
print("CreateFileDevice: Create 'File device 0' if not real dev detected:\n  ", parSet.getValue("CreateFileDevice"))
print()
print("SaveSettingsEnabled: Enable auto-saving dev settings at exit, to the ConfigsDirectory:\n  ", parSet.getValue("SaveSettingsEnabled"))
print()
print("---------------------------------")

rc = dev.isConfigInDeviceSupported()
print("isConfigInDeviceSupported():", rc)
print("   Returns 1 if store of configuration data in the device is supported or 0 if not")
print("   Result:")
if rc==1:
    print("   1: This device has internal non-volatile memory to save config using the saveConfigToDevice() method")
    print("   and at the future load this config to the Pixet core using the loadConfigFromDevice() method,")
    print("   or using the loadFactoryConfig() method if the factory config not found in factory directory.")
    print("   Note: Normally there is stored factory config, but user can overwrite it (very not recommended).")
else:
    print("   0: This device hasn't internal non-volatile memory to load/save config")
    print("   for using with loadConfigFromDevice()/saveConfigToDevice() methods.")
print()

if rc==1: # ConfigInDeviceSupported
    rc = dev.hasConfigInDevice()
    print("hasConfigInDevice()", rc)
    print("   Returns 1 if configuration data are stored in the device or 0 if memory is free")
    print("   Result:")
    if rc==1:
        print("   1: The device has some config stored in the non-volatile memory")
        print("   and this config can be used by the loadConfigFromDevice() method,")
        print("   or the loadFactoryConfig() method if the factory config not found in factory directory.")
    else:
        print("   0: The device has a free non-volatile memory to save config for future use.")
    print()

print("defaultConfigFileName(): Returns default full path for device config file")
print("  ", dev.defaultConfigFileName())
print("   (See back to the ConfigsDirectory for details.)")
print()
print("---------------------------------")

# If you want to use a different configuration than the one stored in the file
# defined by dev.defaultConfigFileName(), you can use one of the following options:
# 1. Use the loadConfigFromDevice()
try:
    dev.loadConfigFromDevice()
    print("dev.loadConfigFromDevice() - OK")
    print("   The config was successfully loaded from the device internal NVM")
    print("   and can be used by the Pixet core.")
except pypixet.PixetError as exc:
    print("   Error: The dev.loadConfigFromDevice() was failed!")
    print("   Error message:", exc.message)
print()
# 2. Use the loadFactoryConfig()
try:
    dev.loadFactoryConfig()
    print("dev.loadFactoryConfig() - OK")
    print("   The config was successfully loaded from the factory config file or from")
    print("   the device internal NVM and can be used by the Pixet core.")
except pypixet.PixetError as exc:
    print("   Error: The dev.loadFactoryConfig() was failed!")
    print("   Error message:", exc.message)
print()
# 3. Use the loadConfigFromFile(path)
try:
    dev.loadConfigFromFile("SomePath")
    print("dev.loadConfigFromFile(path) - OK")
    print("   The config was successfully loaded from the file using the")
    print("   loadConfigFromFile(path) method and can be used by the Pixet core.")
except pypixet.PixetError as exc:
    print("   Error: The dev.loadConfigFromFile(path) was failed!")
    print("   Error message:", exc.message)
print()
print("---------------------------------")

try:
    dev.useCalibration(1)
    print("useCalibration(value) - OK")
    print("   Calibration enable value was successfully set to", dev.isUsingCalibration())
except pypixet.PixetError as exc:
    print("   Error: The dev.useCalibration(value) was failed!")
    print("   Error message:", exc.message)
except AttributeError:
    print("This device have not the useCalibration(use) method")
    # Mpx3, for example
print()

try:
    rc = dev.isUsingCalibration()
    print("isUsingCalibration(): Returns 1 if calibration of a frame data is enabled or 0 if not.")
    print("   Result:")
    if rc==1:
        print("   1: In frame mode, ToT data will be converted to keV")
    else:
        print("   0: Calibration is disabled. Use dev.useCalibration(1) to enable.")
except AttributeError:
    print("This device have not the isUsingCalibration() method")
    # Mpx3, for example
print()

try:
    rc = dev.isConvertToaTimeEnabled()
    print("isConvertToaTimeEnabled(): Returns 1 if ToA convert is enabled or 0 if not.")
    print("   Result:")
    if rc==1:
        print("   1: Convert ToA enabled: On devices with combined OPM support (like the Tpx3),")
        print("   in frame mode, in the ""ToA"" named subframe is values in nanosecs.")
        print("   Or on single-mode devices (like the Medipix), frame from the ToA mode contains nanosecs.")
    else:
        print("   0: Convert ToA is disabled: On devices with combined OPM support (like the Tpx3),")
        print("   in frame mode, two separate ToA subframes will be created:")
        print("      ""ToA"" subframe with raw ToA counter values")
        print("      ""FTOA"" subframe with raw fine ToA counter values")
except AttributeError:
    print("This device have not the isConvertToaTimeEnabled() method.")
    # Timepix, Mpx3, for example (Tpx3 is OK)
print()
print("---------------------------------")    

if dev.chipCount()>1:
    print("dev.chipLayout: The device has more than 1 chip. Chip layout/order information:")
    try:
        layout = dev.chipLayout()
        print("  dev.chipLayout() - OK")
        print("  Width [chips], Height [chips], Chips order, Chips angles:")
        print("   ", layout)
    except pypixet.PixetError as exc:
        print("  Error:", exc.message)
else:
    print("dev.chipLayout: The device has no more than 1 chip.\n  The chip layout/order information is not useful in this case.")
    
print()
print("---------------------------------")     
print("Exit pixet...\n(Terminating all devices and saving their current configurations to pixet.configsDir)")
try:
    pypixet.exit()
    print("pypixet.exit() - OK")
except RuntimeError as exc:
    print("pypixet.exit() failed:", exc)
# pixet/device: using the callbacks:
# (c) 2026 Pavel hudecek, Advacam
#
# This example uses unnecessarily many callbacks,
# but sometimes some may come in handy :-)
#
# Tests list:
#   doSimpleAcquisition
#   doAdvancedAcquisition - frames/normal
#   doAdvancedAcquisition - frames/sw trig.
#   doAdvancedAcquisition - data-driven
#   doContinuousAcquisition (read warning and uncomment to test)
#
# Tested on MiniPix Tpx3 CdTe

import os, sys, time, threading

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

def clbDevACQ_MEAS_STARTED(ev): # (ev.data) is meas. count. In this example is 0 (no finished frames).
    print("clb *** ACQ_MEAS_STARTED", ev.data)

def clbDevACQ_FINISHED(ev): # (ev.data) is number of finished measurements.
    print("clb *** ACQ_FINISHED", ev.data)
    print("  Frame", ev.obj.lastAcqFrame())

def clbDevACQ_NEW_DATA(ev): # new data, (ev.data) is meas. index. In this example is always 0.
    print("clb *** ACQ_NEW_DATA", ev.data)
    print("  Pixels count:", ev.obj.lastAcqPixels().totalPixelCount())

def clbDevACQ_FAILED(ev): # Acq failed (ev.data) is error code form the Pixet core.
    print("clb *** ACQ_FAILED", ev.data)
    
def callbackDEV_STATUS_CHANGED(ev): # Device status changed
    print("clb *** DEV_STATUS_CHANGED", ev.data) 

def clbDevACQ_SERIE_STARTED(ev):
    print ("clb *** ACQ_SERIE_STARTED", ev.data)
    
def clbDevACQ_SERIE_FINISHED(ev):
    print ("clb *** ACQ_SERIE_FINISHED", ev.data)
    
def clbDevACQ_MEAS_FINISHED(ev):
    print ("clb *** ACQ_MEAS_FINISHED", ev.data)
    
def clbDevACQ_ABORTING(ev):
    print ("clb *** ACQ_ABORTING", ev.data)
    
def clbDevACQ_ABORTED(ev):
    print ("clb *** ACQ_ABORTED", ev.data)
    
def clbDevACQ_SWTRG_READY(ev): # ready and waiting for software trigger
    print ("clb *** ACQ_SWTRG_READY", ev.data)
    # dev.doSoftwareTrigger(parameter reserved for future use)
    try:
        ev.obj.doSoftwareTrigger(0)
        print ("  doSoftwareTrigger - OK")
    except pypixet.PixetError as exc:
        print("  Error:", exc.message)
    
def clbDevPX_EVENT_TPX3STG_CHANGED(ev): # settings of Timepix3 was changed (OPM etc)
    print ("clb *** PX_EVENT_TPX3STG_CHANGED", ev.data)
    
def clbDevPX_EVENT_LOCK_CHANGED(ev):
    print ("clb *** PX_EVENT_LOCK_CHANGED", ev.data)  
    
def clbDevPX_EVENT_PIXCFG_CHANGED(ev):
    print ("clb *** PX_EVENT_PIXCFG_CHANGED", ev.data)

def clbDevPX_DATAEVENT_BEFORE_SAVE(ev):
    print ("clb *** PX_DATAEVENT_BEFORE_SAVE", ev.data)
    
def clbDevPX_EVENT_DEV_CFG_CHANGED(ev):
    print ("clb *** PX_EVENT_DEV_CFG_CHANGED", ev.data)
    
def clbDevPX_EVENT_CFG_LOADING_PROGRESS(ev):
    print ("clb *** PX_EVENT_CFG_LOADING_PROGRESS", ev.data)
    
def clbPxPX_EVENT_NEW_DEVICE(ev): # (ev.data) is device handle (32b integer)
    print ("clb *** PX_EVENT_NEW_DEVICE", ev.data)
    
def clbPxPX_EVENT_DEVICE_REMOVED(ev):
    print ("clb *** PX_EVENT_DEVICE_REMOVED", ev.data)
    
def clbPxPX_EVENT_EXIT(ev):
    print ("clb *** PX_EVENT_EXIT", ev.data)

def clbDevPX_EVENT_BIAS_CHANGED(ev):
    print ("clb *** PX_EVENT_BIAS_CHANGED", ev.data)
    print("  Bias:", ev.obj.bias())

def regHandler(regarr, obj, name, callbackFn): # ----------------------------------------
    try:
        rc = obj.registerEvent(name, callbackFn)
        regarr.append(rc)
        print("Registered:", name, "fn:", callbackFn.__name__, "rc:", rc)
    except pypixet.PixetError as exc:
        print("Name:", name, "fn:", callbackFn.__name__)
        print("  Error:", exc.message)

def timeoutInput(prompt, timeout, pressMsg="", timeoutMsg=""): # ------------------------
    print(prompt, flush=True)
    result = [False, ""]

    def inner():
        result[0] = False
        result[1] = input()
        result[0] = True

    thread = threading.Thread(target=inner)
    # No direct terminate method for thread, must be daemon to be terminated at program end.
    thread.daemon = True
    thread.start()
    for n in range(timeout):
        if result[0]:
            thread.join()
            break
        time.sleep(1)
        print(".", end='', flush=True)
    print()
    print(pressMsg if result[0] else timeoutMsg)
    return result

def devsList(devices): # ----------------------------------------------------------------
    chipTypes = ["(unknown 0)", "MXR", "TPX", "MPX3", "TPX3", "TPX2", "MPX4", "TPX4"]
    print("devices[] (idx, device name, [chips list], chip type, material):")
    for n in range(len(devices)):
        dev = devices[n]
        print("  ", n, ":", dev.fullName(), dev.chipIDs(), chipTypes[dev.chipType()], dev.sensorType(0))
    if len(devices)==0 or devices[0].fullName()=="FileDevice 0":
        print("  (No real devices in list)")


regPix = []
print("register Pixet Events...")
# registerEvent(name, CallFunc)
regHandler(regPix, pixet, pixet.EventName.NEW_DEVICE, clbPxPX_EVENT_NEW_DEVICE)
regHandler(regPix, pixet, pixet.EventName.DEVICE_REMOVED, clbPxPX_EVENT_DEVICE_REMOVED)
regHandler(regPix, pixet, pixet.EventName.EXIT, clbPxPX_EVENT_EXIT)

devices = pixet.devices()
devsList(devices)
print("---------------------------------")

if len(devices)>0 and devices[0].fullName()!="FileDevice 0":
    dev = devices[0]
    print("Device 0 selected")
else:
    print("No real devices found, please connect it in next step")

timeoutInput(
    "Insert new device and press any key (timeout 10 sec) or press a key to continue without new device",
    10, "<key pressed>", "<Key timeout expired>"
)

print("pixet.refreshDevices...")
try:
    pixet.refreshDevices()
    print("pixet.refreshDevices - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)
print("---------------------------------")

print("Try new devices list:")
devices = pixet.devices()

devsList(devices)
print("---------------------------------")

if len(devices)==0 or devices[0].fullName()=="FileDevice 0":
    print("  No devices connected")
    print("Exit pixet...")
    pypixet.exit()
    exit()

dev = devices[0]
print("Device 0 selected")

regDev = []
print("register device Events...")
# registerEvent(name, CallFunc)
regHandler(regDev, dev, pixet.EventName.ACQ_MEAS_STARTED, clbDevACQ_MEAS_STARTED)
regHandler(regDev, dev, pixet.EventName.ACQ_FINISHED, clbDevACQ_FINISHED)
regHandler(regDev, dev, pixet.EventName.ACQ_NEW_DATA, clbDevACQ_NEW_DATA)
regHandler(regDev, dev, pixet.EventName.ACQ_FAILED, clbDevACQ_FAILED)
regHandler(regDev, dev, pixet.EventName.DEV_STATUS_CHANGED, callbackDEV_STATUS_CHANGED)

regHandler(regDev, dev, pixet.EventName.ACQ_SERIE_STARTED, clbDevACQ_SERIE_STARTED)
regHandler(regDev, dev, pixet.EventName.ACQ_SERIE_FINISHED, clbDevACQ_SERIE_FINISHED)
regHandler(regDev, dev, pixet.EventName.ACQ_MEAS_FINISHED, clbDevACQ_MEAS_FINISHED)
regHandler(regDev, dev, pixet.EventName.ACQ_ABORTING, clbDevACQ_ABORTING)
regHandler(regDev, dev, pixet.EventName.ACQ_ABORTED, clbDevACQ_ABORTED)
regHandler(regDev, dev, pixet.EventName.ACQ_SWTRG_READY, clbDevACQ_SWTRG_READY)

regHandler(regDev, dev, pixet.EventName.TPX3STG_CHANGED, clbDevPX_EVENT_TPX3STG_CHANGED)
regHandler(regDev, dev, pixet.EventName.LOCK_CHANGED, clbDevPX_EVENT_LOCK_CHANGED)
regHandler(regDev, dev, pixet.EventName.PIXCFG_CHANGED, clbDevPX_EVENT_PIXCFG_CHANGED)
regHandler(regDev, dev, pixet.EventName.DEV_CFG_CHANGED, clbDevPX_EVENT_DEV_CFG_CHANGED)
regHandler(regDev, dev, pixet.EventName.CFG_LOADING_PROGRESS, clbDevPX_EVENT_CFG_LOADING_PROGRESS)
regHandler(regDev, dev, pixet.EventName.BIAS_CHANGED, clbDevPX_EVENT_BIAS_CHANGED)

rbsde = 0
try:
    rbsde = dev.registerBeforeSaveDataEvent(clbDevPX_DATAEVENT_BEFORE_SAVE)
    print("registerBeforeSaveDataEvent", rbsde, "- OK")
except pypixet.PixetError as exc:
    print("registerBeforeSaveDataEvent error:", exc.message)

print("==================================================================")
print()

# Available Tpx3OpMode options: TOA, TOATOT, EVENT_ITOT
opm = pixet.Tpx3OpMode.TOA
print("mode set:", opm)
# set Timepix3 operation mode
try:
    dev.setOperationMode(opm)
    print("setOperationMode - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print("==================================================================")
print("doSensorRefresh...")        
try:
    dev.doSensorRefresh()
    print("doSensorRefresh - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print("==================================================================")
print()

testTime = 2

print("doSimpleAcquisition - save file - start")
# doSimpleAcquisition(count, time, fileName='')
try:
    dev.doSimpleAcquisition(3, testTime, os.path.join(outPath, "SimpleSave.txt"))
    print("dev.doSimpleAcquisition - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("==================================================================")
print()

print("doAdvancedAcquisition - frames/normal - start")
# doAdvancedAcquisition(count, time, acqType, acqMode, fileType, fileFlags, fileName)
try:
    dev.doAdvancedAcquisition(5, testTime, pixet.AcqType.FRAMES, pixet.AcqMode.NORMAL, pixet.FileType.NONE, 0, "")
    print("doAdvancedAcquisition - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("==================================================================")
print()

print("doAdvancedAcquisition - frames/sw trig. - start")
# doAdvancedAcquisition(count, time, acqType, acqMode, fileType, fileFlags, fileName)
try:
    dev.doAdvancedAcquisition(5, testTime, pixet.AcqType.FRAMES, pixet.AcqMode.TRG_SWSTART, pixet.FileType.NONE, 0, "")
    print("doAdvancedAcquisition - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("==================================================================")
print()

print("doAdvancedAcquisition - data-driven - start")
# doAdvancedAcquisition(count, time, acqType, acqMode, fileType, fileFlags, fileName)
# in data-driven mode count must be >0, value is ignored
try:
    dev.doAdvancedAcquisition(1, testTime, pixet.AcqType.DATADRIVEN, pixet.AcqMode.NORMAL, pixet.FileType.NONE, 0, "")
    print("doAdvancedAcquisition - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)
print("Note: If no callbacks 'ACQ_NEW_DATA' occurred or pixels count is 0, must use longer time or particle source")


print()
print("==================================================================")
print()

timeLimit = testTime * 13

print("doContinuousAcquisition start")
# dev.doContinuousAcquisition(BuffCount, time, mode)
try:
    dev.doContinuousAcquisition(5, testTime, pixet.AcqMode.CONTINUOUS)
    print("doContinuousAcquisition - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

timeoutInput(
    f"Press any key to abort continuous acquisition or wait for timeout {timeLimit} sec...",
    timeLimit, "<key pressed>", "<Key timeout expired>"
)

print("abortOperation...")
try:
    dev.abortOperation()
    print("dev.abortOperation - OK")
except pypixet.PixetError as exc:
    print("Error:", exc.message)

print()
print("==================================================================")
print()

print("unregisterEvent pixet...")
for reg in regPix:
    try:
        pixet.unregisterEvent(reg)
        print("unregisterEvent", reg, "- OK")
    except pypixet.PixetError as exc:
        print("unregisterEvent", reg, "error:", exc.message)

print("unregisterEvent dev...")
for reg in regDev:
    try:
        dev.unregisterEvent(reg)
        print("unregisterEvent", reg, "- OK")
    except pypixet.PixetError as exc:
        print("unregisterEvent", reg, "error:", exc.message)

try:
    dev.unregisterBeforeSaveDataEvent(rbsde)
    print("unregisterBeforeSaveDataEvent", rbsde, "- OK")
except pypixet.PixetError as exc:
    print("unregisterBeforeSaveDataEvent error:", exc.message)

print("pixet core exit...")

print()
print("---------------------------------")
print("Exit pixet...")
try:
    pypixet.exit()
    print("pypixet.exit() - OK")
except RuntimeError as exc:
    print("Error:", exc)

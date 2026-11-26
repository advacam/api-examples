# pixet/device:
# (c) 2026 Pavel hudecek, Advacam
#
# The too simple example

try:
    import pypixet
except:
    print("import pypixet failed:\nCopy this file to the API package or Pixet program directory and run in it")
    exit()

print("This is too simple examle.")
print("Warning:\nMeasuring something with unknown settings and try save unknown data type to the png image.")
print()
print("dev.loadFactoryConfig() and dev.setOperationMode is strongly recommended")
print("See other examples")

pixet = pypixet.start()
dev = devices[0]
dev.doSimpleAcquisition(5, 1, "test.png")

pypixet.exit()

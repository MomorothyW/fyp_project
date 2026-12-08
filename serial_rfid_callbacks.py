"""
RFID serial callbacks.

The Arduino (rfid_to_td.ino) sends one line per tag read: "ID:<n>".
  ID:1 doll, ID:2 camera, ID:3 ore, ID:4 card, ID:0 unknown tag (followed by a "UID:xx xx xx xx" line).

Each valid line writes the raw id into the rfid_id Constant CHOP and, for ids that map to
a model, runs a scatter -> swap -> gather transition:
  1. "active" goes to 0: lag1 eases it down and blend1 scatters the current model's particles.
  2. After _SCATTER_MS, while the particles are scattered, "model" switches switch_model.
  3. "active" goes back to 1: the particles gather into the new model's shape.
active: 0 = fully scattered, 1 = fully gathered. A tap during a transition retargets it.

serial_rfid's Port parameter is the expression `mod('serial_rfid_callbacks').findArduinoPort(me)`,
so each machine picks its own Arduino port. It re-scans when serial_rfid's Active is toggled
off and on (e.g. after plugging the Arduino in late). To force a port, set Port to Constant mode.
"""

# RFID id -> switch_model input index
# switch_model inputs: 0 sprinkle_camera, 1 sprinkle_bunny (doll), 2 sprinkle_stone (ore), 3 sprinkle_card
_MODEL_INDEX_BY_ID = {1: 1, 2: 0, 3: 2, 4: 3}

# How long the old model scatters before the swap (lag1 falls over ~1.5 to 2.5 s).
_SCATTER_MS = 1800
# lag1 'active' below this counts as already scattered: swap without waiting.
_SCATTERED_BELOW = 0.05

_pendingModel = None
_swapToken = 0

# Substrings of Arduino / USB-serial port names: macOS (cu.usbmodem, cu.usbserial, CH340, CP210x), Linux.
_ARDUINO_PORT_HINTS = ('usbmodem', 'usbserial', 'wchusbserial', 'slab_usbtouart', 'ttyacm', 'ttyusb')


def findArduinoPort(serialDat: serialDAT) -> str:
	"""Find the Arduino's port in the Serial DAT's port menu; '' when none is plugged in."""
	if not serialDat.par.active.eval():
		return ''
	ports = [str(p) for p in serialDat.par.port.menuNames]
	for port in ports:
		if any(hint in port.lower() for hint in _ARDUINO_PORT_HINTS):
			return port
	# Windows: COM1 is usually the motherboard port; the Arduino is normally the highest COM number.
	comPorts = [p for p in ports if p.upper().startswith('COM') and p[3:].isdigit() and p.upper() != 'COM1']
	if comPorts:
		return max(comPorts, key=lambda p: int(p[3:]))
	return ''


def onReceive(dat: serialDAT, rowIndex: int, message: str, byteData: bytes) -> None:
	line = message.strip()
	if not line.startswith('ID:'):
		return
	try:
		rfid = int(line[3:])
	except ValueError:
		return
	rfidChop = op('rfid_id')
	rfidChop.par.const0value = rfid
	if rfid in _MODEL_INDEX_BY_ID:
		requestModel(rfidChop, _MODEL_INDEX_BY_ID[rfid])


def requestModel(rfidChop: constantCHOP, model: int) -> None:
	"""Scatter the current model, then swap to `model` and gather it."""
	global _pendingModel, _swapToken
	if model == _pendingModel:
		return
	if _pendingModel is None and model == int(rfidChop.par.const1value.eval()):
		rfidChop.par.const2value = 1
		return
	_swapToken += 1
	_pendingModel = model
	rfidChop.par.const2value = 0
	if op('lag1')['active'].eval() < _SCATTERED_BELOW:
		_finishSwap(rfidChop, model, _swapToken)
	else:
		run(_finishSwap, rfidChop, model, _swapToken, delayMilliSeconds=_SCATTER_MS)


def _finishSwap(rfidChop: constantCHOP, model: int, token: int) -> None:
	"""Switch to the model while scattered, then gather; stale tokens are ignored."""
	global _pendingModel
	if token != _swapToken:
		return
	_pendingModel = None
	rfidChop.par.const1value = model
	rfidChop.par.const2value = 1

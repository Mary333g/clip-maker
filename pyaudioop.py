# Stub for Python 3.13 — audioop was removed, pydub looks for pyaudioop as fallback.
# We don't use pydub's audio processing directly (ffmpeg handles everything),
# so a no-op stub is enough to let gradio import without crashing.

def bias(fragment, width, bias): return fragment
def add(fragment1, fragment2, width): return fragment1
def mul(fragment, width, factor): return fragment
def max(fragment, width): return 0
def minmax(fragment, width): return (0, 0)
def avg(fragment, width): return 0
def rms(fragment, width): return 0
def cross(fragment, width): return 0
def lin2lin(fragment, width, newwidth): return fragment
def ratecv(fragment, width, nchannels, inrate, outrate, state, weightA=1, weightB=0):
    return fragment, state
def lin2ulaw(fragment, width): return b""
def ulaw2lin(fragment, width): return b""
def lin2alaw(fragment, width): return b""
def alaw2lin(fragment, width): return b""
def lin2adpcm(fragment, width, state): return b"", state
def adpcm2lin(fragment, width, state): return b"", state
def tostereo(fragment, width, lfactor, rfactor): return fragment
def tomono(fragment, width, lfactor, rfactor): return fragment
def findfit(fragment, reference): return 0, 0.0
def findfactor(fragment, reference): return 0.0
def findmax(fragment, length): return 0
def getsample(fragment, width, index): return 0
def reverse(fragment, width): return fragment

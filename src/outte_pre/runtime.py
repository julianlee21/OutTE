"""Use the JIDT library shipped by the pinned IDTxl release."""
from functools import lru_cache
import hashlib
from importlib import metadata, resources
from pathlib import Path

import jpype

IDTXL_COMMIT = "8d3dacfabe92715e69032310dcb043d9a46d01b9"
JIDT_SHA256 = "2d367c244b729877fdaf0608884cf97ae964a8035c3020215b799812143a5b11"


@lru_cache(maxsize=1)
def bundled_jar():
    if metadata.version("idtxl") not in {"1.6", "1.6.0"}:
        raise RuntimeError("This release requires the official IDTxl v1.6.0 package.")
    jar = Path(str(resources.files("idtxl").joinpath("infodynamics.jar"))).resolve()
    if not jar.is_file():
        raise RuntimeError("IDTxl's JIDT resource is missing. Reinstall from requirements.txt.")
    if hashlib.sha256(jar.read_bytes()).hexdigest() != JIDT_SHA256:
        raise RuntimeError("The installed JIDT resource differs from the pinned IDTxl release.")
    return jar


def kernel_class():
    jar = bundled_jar()
    if not jpype.isJVMStarted():
        jpype.startJVM(jpype.getDefaultJVMPath(), "-ea", classpath=[str(jar)])
    try:
        cls = jpype.JClass("infodynamics.measures.continuous.kernel.TransferEntropyCalculatorMultiVariateKernel")
    except TypeError as exc:
        raise RuntimeError("JIDT is unavailable in the active JVM. Start OutTE in a fresh process.") from exc
    location = cls.class_.getProtectionDomain().getCodeSource().getLocation()
    java_file = jpype.JClass("java.io.File")(location.toURI())
    if Path(str(java_file.getCanonicalPath())) != jar:
        raise RuntimeError("A different JIDT is already active. Start OutTE in a fresh process.")
    return cls

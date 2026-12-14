"""Inspect the Cubism Core used by VTube Studio with the same motion values."""
import argparse
import ctypes as ct
from pathlib import Path

P = ct.c_void_p
I = ct.c_int
U = ct.c_uint
F = ct.c_float


def inspect(dll, moc):
    core = ct.CDLL(str(dll.resolve()))

    def call(name, output, *args):
        fn = getattr(core, "csm" + name)
        fn.restype, fn.argtypes = output, list(args)
        return fn

    def aligned(size, alignment):
        buf = ct.create_string_buffer(size + alignment)
        ptr = (ct.addressof(buf) + alignment - 1) & -alignment
        return buf, ptr

    print("Cubism Core version:",hex(call("GetVersion", U)()))
    content = moc.read_bytes()
    moc_data, address = aligned(len(content), 64)
    ct.memmove(address, content, len(content))
    handle = call("ReviveMocInPlace", P, P, U)(address, len(content))
    if not handle:
        raise RuntimeError("Could not revive MOC3")
    size = call("GetSizeofModel", U, P)(handle)
    model_data, ptr = aligned(size, 16)
    model = call("InitializeModelInPlace", P, P, P, U)(handle, ptr, size)
    if not model:
        raise RuntimeError("Could not initialize MOC3")
    count = call("GetParameterCount", I, P)(model)
    ids = call("GetParameterIds", ct.POINTER(ct.c_char_p), P)(model)
    values = call("GetParameterValues", ct.POINTER(F), P)(model)
    params = {ids[i].decode(): i for i in range(count)}
    dc = call("GetDrawableCount", I, P)(model)
    draw_ids = call("GetDrawableIds", ct.POINTER(ct.c_char_p), P)(model)
    draw = {draw_ids[i].decode():i for i in range(dc)}
    opacities = call("GetDrawableOpacities", ct.POINTER(F), P)(model)
    positions = call("GetDrawableVertexPositions", ct.POINTER(ct.POINTER(F)), P)(model)
    order_call = "GetRenderOrders" if hasattr(core,"csmGetRenderOrders") else "GetDrawableRenderOrders"
    orders = call(order_call, ct.POINTER(I), P)(model)
    print("Count",dc,"order_fn",order_call)
    drawable_orders = call("GetDrawableDrawOrders", ct.POINTER(I), P)(model)
    update = call("UpdateModel", None, P)
    cases = ("ScleraR","ScleraL","UpperLidR","UpperLidL","BlinkR","BlinkL",
             "Lip","BrowR","Fringe0142","ExplainJoined47_095")
    reset = call("ResetDrawableDynamicFlags", None, P)
    for key in (0, 95, 104):
        values[params["ParamNagiTrackingFrame"]] = key
        values[params["ParamEyeLOpen"]] = 1
        values[params["ParamEyeROpen"]] = 1
        values[params["ParamNagiBowEyeClose"]] = 0
        reset(model)
        update(model)
        print("Frame",key)
        for name in cases:
            i=draw[name]
            v=positions[i]
            print(name, round(opacities[i], 4), drawable_orders[i], orders[i], round(v[0], 6), round(v[1], 6))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("dll",type=Path)
    parser.add_argument("moc",type=Path)
    p=parser.parse_args()
    inspect(p.dll,p.moc)

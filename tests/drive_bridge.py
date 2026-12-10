"""Run GSswmm.dll the way GoldSim does, without GoldSim.

Use it to check a model setup (JSON names, units, run length) or a new build.

    python drive_bridge.py <folder> [steps] [--input INDEX=VALUE ...]

<folder> holds GSswmm.dll, swmm5.dll, model.inp and SwmmGoldSimBridge.json.
[steps] is the number of GoldSim time steps after time 0 (default: run until
SWMM reaches its end). Inputs are 0 unless set with --input, for example
--input 1=0.5 sends 0.5 to input 1 at every step.

Calls made, in GoldSim's order: version (2), argument counts (3),
initialize (0), calculate (1) at time 0 and then once per step, cleanup (99).
The bridge writes model.rpt, model.out and bridge_debug.log in <folder>.
"""
import argparse
import ctypes
import json
import os
import sys

XF_INITIALIZE, XF_CALCULATE, XF_REP_VERSION, XF_REP_ARGUMENTS, XF_CLEANUP = 0, 1, 2, 3, 99


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder")
    ap.add_argument("steps", nargs="?", type=int, default=None)
    ap.add_argument("--input", action="append", default=[], metavar="INDEX=VALUE")
    args = ap.parse_args()

    folder = os.path.abspath(args.folder)
    for f in ("GSswmm.dll", "swmm5.dll", "model.inp", "SwmmGoldSimBridge.json"):
        if not os.path.exists(os.path.join(folder, f)):
            sys.exit(f"Missing {f} in {folder}")
    os.chdir(folder)  # the bridge opens its files in the working folder, as in GoldSim

    cfg = json.load(open("SwmmGoldSimBridge.json"))
    out_names = {o["index"]: f'{o["name"]} {o["property"]}' for o in cfg["outputs"]}
    # room for every slot the JSON could name; the bridge reports the real counts
    room = 2 + max([len(cfg["inputs"]), len(cfg["outputs"]), int(cfg.get("input_count", 0)),
                    int(cfg.get("output_count", 0))] +
                   [int(e["index"]) + 1 for e in cfg["inputs"] + cfg["outputs"]])

    # load GSswmm.dll so that it finds swmm5.dll beside it
    dll = ctypes.WinDLL(os.path.join(folder, "GSswmm.dll"), winmode=0x8)
    fn = dll.SwmmGoldSimBridge
    fn.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_int),
                   ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_double)]
    fn.restype = None
    inargs = (ctypes.c_double * room)()
    outargs = (ctypes.c_double * room)()
    status = ctypes.c_int(0)

    for item in args.input:
        k, v = item.split("=")
        inargs[int(k)] = float(v)

    def call(method):
        status.value = 0
        fn(method, ctypes.byref(status), inargs, outargs)
        if status.value == 0:
            return None
        if status.value == -1:  # outargs[0] holds a pointer to the message
            ptr = ctypes.cast(outargs, ctypes.POINTER(ctypes.c_uint64))[0]
            return ctypes.string_at(ptr).decode("latin-1")
        return f"failed (status {status.value})"

    call(XF_REP_VERSION)
    print(f"GSswmm.dll version {outargs[0]:g}")
    err = call(XF_REP_ARGUMENTS)
    if err:
        sys.exit(f"Argument counts: {err}")
    n_in, n_out = int(outargs[0]), int(outargs[1])
    print(f"JSON: {n_in} inputs, {n_out} outputs")
    if n_out != int(cfg.get("output_count", n_out)) or n_in != int(cfg.get("input_count", n_in)):
        print(f"Note: the JSON's input_count/output_count ({cfg.get('input_count')}/"
              f"{cfg.get('output_count')}) differ from its lists; GoldSim uses {n_in}/{n_out}.")

    err = call(XF_INITIALIZE)
    if err:
        call(XF_CLEANUP)
        sys.exit(f"Initialize: {err}")

    first = last = None
    step = 0
    while args.steps is None or step <= args.steps:
        err = call(XF_CALCULATE)
        if err:
            if args.steps is None and "past the end" in err:
                break  # ran to SWMM's end
            call(XF_CLEANUP)
            sys.exit(f"Step {step}: {err}")
        values = [outargs[i] for i in range(n_out)]
        first = first or values
        last = values
        step += 1
    call(XF_CLEANUP)

    print(f"Ran time 0 plus {step - 1} steps without errors.")
    print(f"{'output':<40}{'time 0':>14}{'last step':>14}")
    for i in range(n_out):
        print(f"{out_names.get(i, i):<40}{first[i]:>14.6g}{last[i]:>14.6g}")


if __name__ == "__main__":
    main()

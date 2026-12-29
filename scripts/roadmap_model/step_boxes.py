"""Bodies of a STEP file with their names, assembly paths and axis-aligned boxes (mm, CAD frame of the file).
step_boxes.py <file.step> <out.csv>
Columns as the body manifest of the hardware package: body, assembly path, xmin, ymin, zmin, xmax, ymax, zmax.
Light job: reads the file with OCP (XCAF reader, names on), one box per solid (or per leaf shape without solids)."""
import csv
import sys

from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
try:
    from OCP.TDF import TDF_LabelSequence
except ImportError:  # OCP 8: the sequence types live in OCP.collections
    try:
        from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
    except ImportError:
        from OCP.OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFDoc import XCAFDoc_DocumentTool


def name_of(label):
    n = TDataStd_Name()
    if label.FindAttribute(TDataStd_Name.GetID_s(), n):
        return n.Get().ToExtString()
    return ""


def box_of(shape):
    b = Bnd_Box()
    BRepBndLib.Add_s(shape, b)
    if b.IsVoid():
        return None
    lo, hi = b.CornerMin(), b.CornerMax()
    return [round(v, 3) for v in (lo.X(), lo.Y(), lo.Z(), hi.X(), hi.Y(), hi.Z())]


def main():
    src, out = sys.argv[1], sys.argv[2]
    doc = TDocStd_Document(TCollection_ExtendedString("XCAF"))
    rd = STEPCAFControl_Reader()
    rd.SetNameMode(True)
    if rd.ReadFile(src) != IFSelect_RetDone:
        raise SystemExit("cannot read " + src)
    rd.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    rows = []

    def walk(label, loc, path):
        name = name_of(label)
        if st.IsAssembly_s(label):
            comps = TDF_LabelSequence()
            st.GetComponents_s(label, comps)
            for i in range(1, comps.Length() + 1):
                c = comps.Value(i)
                ref = TDF_Label()
                if st.GetReferredShape_s(c, ref):
                    walk(ref, loc.Multiplied(st.GetLocation_s(c)), path + [name])
            return
        shape = st.GetShape_s(label).Moved(loc)
        solids = []
        ex = TopExp_Explorer(shape, TopAbs_SOLID)
        while ex.More():
            solids.append(ex.Current())
            ex.Next()
        for k, s in enumerate(solids or [shape]):
            b = box_of(s)
            if b:
                rows.append([name if len(solids) < 2 else "%s (solid %d)" % (name, k + 1), " / ".join(p for p in path if p)] + b)

    free = TDF_LabelSequence()
    st.GetFreeShapes(free)
    for i in range(1, free.Length() + 1):
        walk(free.Value(i), TopLoc_Location(), [])
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["body", "assembly path", "xmin", "ymin", "zmin", "xmax", "ymax", "zmax"])
        w.writerows(rows)
    print("%d bodies -> %s" % (len(rows), out))


if __name__ == "__main__":
    main()

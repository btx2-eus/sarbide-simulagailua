import AppKit
// La Lagunako haztapen-taulak (irudi-PDFak) irakurtzeko: gridcells irudia.png x0 x1 y0 y1
// Eskualdeko sareta-lerroak bilatzen ditu (pixel ilunen % > 60 duten zutabe/errenkadak) eta gelaxka bakoitza sailkatzen du:
// "." hutsik, "1" = 0,1, "2" = 0,2 (azken zifraren behealdeko trazuaren zabalera: "2"k marra horizontala du, "1"ek ez).
// Irteera: "V [x…]", "H [y…]" eta errenkada bakoitzeko lerro bat: "<i> <gelaxkak> <y>".
let a = CommandLine.arguments
let rep = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: a[1])))!
let X0 = Int(a[2])!, X1 = Int(a[3])!, Y0 = Int(a[4])!, Y1 = Int(a[5])!
let W = X1 - X0, H = Y1 - Y0
var dark = [[Bool]](repeating: [Bool](repeating: false, count: W), count: H)
for y in 0..<H { for x in 0..<W {
  let c = rep.colorAt(x: X0 + x, y: Y0 + y)!.usingColorSpace(.deviceRGB)!
  dark[y][x] = max(c.redComponent, c.greenComponent, c.blueComponent) < 0.45 } }
func lines(_ frac: [Double]) -> [Int] { var r: [Int] = []; var i = 0
  while i < frac.count { if frac[i] > 0.6 { var j = i; while j < frac.count && frac[j] > 0.6 { j += 1 }; r.append((i + j) / 2 + 0); i = j } else { i += 1 } }; return r }
let vx = lines((0..<W).map { x in Double((0..<H).filter { dark[$0][x] }.count) / Double(H) })
let hy = lines((0..<H).map { y in Double(dark[y].filter { $0 }.count) / Double(W) })
print("V", vx.map { $0 + X0 }); print("H", hy.map { $0 + Y0 })
for r in 0..<(hy.count - 1) { var s = ""
  for c in 0..<(vx.count - 1) {
    let xa = vx[c] + 6, xb = vx[c+1] - 6, ya = hy[r] + 6, yb = hy[r+1] - 6
    var pts: [(Int, Int)] = []
    if xb > xa && yb > ya { for y in ya..<yb { for x in xa..<xb where dark[y][x] { pts.append((x, y)) } } }
    if pts.count < 20 { s += "."; continue }
    let mx = pts.map { $0.0 }.max()!
    // last glyph: dark columns within 22px of rightmost; ignore comma (below baseline handled by using top part bbox)
    let g = pts.filter { $0.0 > mx - 20 }
    let gy1 = g.map { $0.1 }.max()!
    let bottom = g.filter { $0.1 >= gy1 - 3 }
    let wb = bottom.map { $0.0 }.max()! - bottom.map { $0.0 }.min()!
    s += wb > 9 ? "2" : "1"
  }
  print(String(format: "%2d", r), s, hy[r] + Y0)
}

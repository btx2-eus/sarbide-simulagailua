import AppKit
let path = CommandLine.arguments[1]
let img = NSImage(contentsOfFile: path)!
let rep = NSBitmapImageRep(data: img.tiffRepresentation!)!
let W = rep.pixelsWide, H = rep.pixelsHigh
while let line = readLine() {
  let p = line.split(separator: " ").map { Double($0)! }
  let cx = Int(p[0] * Double(W)), cy = Int(p[1] * Double(H))
  var vals: [Double] = []
  for dx in -6...6 { for dy in [-11,-10,-9, 9, 10, 11] {
    let x = min(max(cx+dx,0),W-1), y = min(max(cy+dy,0),H-1)
    let c = rep.colorAt(x: x, y: y)!.usingColorSpace(.deviceRGB)!
    vals.append((c.redComponent + c.greenComponent + c.blueComponent) / 3 * 255)
  }}
  vals.sort()
  print(Int(vals[vals.count/2]))
}

import Foundation
import AppKit
// usage: vrules <png> <y0> <y1>  → x of pixel columns that are ≥90% dark between y0 and y1 (vertical rules)
let a = CommandLine.arguments
guard let img = NSImage(contentsOfFile: a[1]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let rep = NSBitmapImageRep(cgImage: cg)
let y0 = Int(a[2])!, y1 = Int(a[3])!
for x in 0..<cg.width {
  var dark = 0
  for y in y0..<y1 { if let c = rep.colorAt(x: x, y: y), c.brightnessComponent < 0.5 { dark += 1 } }
  if Double(dark) >= 0.9 * Double(y1 - y0) { print(x) }
}

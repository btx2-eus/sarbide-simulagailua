import Foundation
import AppKit
// usage: rules <png> <x0> <x1>  → y of pixel rows that are ≥80% dark between x0 and x1 (horizontal rules)
let a = CommandLine.arguments
guard let img = NSImage(contentsOfFile: a[1]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let rep = NSBitmapImageRep(cgImage: cg)
let x0 = Int(a[2])!, x1 = Int(a[3])!
for y in 0..<cg.height {
  var dark = 0
  for x in x0..<x1 { if let c = rep.colorAt(x: x, y: y), c.brightnessComponent < 0.5 { dark += 1 } }
  if Double(dark) >= 0.8 * Double(x1 - x0) { print(y) }
}

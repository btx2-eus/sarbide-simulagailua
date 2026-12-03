import Foundation
import Vision
import AppKit
// usage: ocr <png>  → one line per word: "x0 y0 x1 y1<TAB>word" in pixel coords (top-left origin)
let path = CommandLine.arguments[1]
guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let W = Double(cg.width), H = Double(cg.height)
let req = VNRecognizeTextRequest()
req.recognitionLevel = .accurate
req.recognitionLanguages = ["es-ES"]
req.usesLanguageCorrection = false
try VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
for o in req.results ?? [] {
  guard let t = o.topCandidates(1).first else { continue }
  let s = t.string
  var i = s.startIndex
  while i < s.endIndex {
    while i < s.endIndex && s[i] == " " { i = s.index(after: i) }
    var j = i
    while j < s.endIndex && s[j] != " " { j = s.index(after: j) }
    if i < j, let bo = try? t.boundingBox(for: i..<j) {
      let b = bo.boundingBox
      print(String(format: "%.0f %.0f %.0f %.0f\t", b.minX*W, (1-b.maxY)*H, b.maxX*W, (1-b.minY)*H) + String(s[i..<j]))
    }
    i = j
  }
}

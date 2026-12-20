import Foundation
import NaturalLanguage

struct Feed: Decodable {
    let expected: String
    let titles: [String]
}

struct Finding: Encodable {
    let title: String
    let expected: String
    let detected: String
    let assessment: String
}

let data = FileHandle.standardInput.readDataToEndOfFile()
let feeds = try JSONDecoder().decode([Feed].self, from: data)
let findings = feeds.flatMap { feed in
    feed.titles.map { title in
        let recognizer = NLLanguageRecognizer()
        recognizer.processString(title)
        let best = recognizer.languageHypotheses(withMaximum: 1).first
        let detected = best?.key.rawValue ?? "unknown"
        let base = detected.components(separatedBy: "-")[0]
        let confident = (best?.value ?? 0) >= 0.8
        let assessment = confident ? (base == feed.expected ? "likely match" : "possible mismatch") : "uncertain"
        return Finding(title: title, expected: feed.expected, detected: detected, assessment: assessment)
    }
}
FileHandle.standardOutput.write(try JSONEncoder().encode(findings))

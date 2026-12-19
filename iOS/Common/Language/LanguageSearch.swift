import Foundation

/// Finding a language in the picker by any name it goes by: its own (中文), its name in English or in any of the app's languages
/// (Chinese, Chinesisch), and the ways people type it (zhongwen, hanyu, putonghua). The same data and the same rules on every
/// system: Languages.json, made from i18n/languages.json by tools/i18n/build.py.
nonisolated enum LanguageSearch {
    struct Entry: Sendable {
        let names: [String: String]
        let words: [String]
    }

    static let data: [String: Entry] = {
        guard let u = Bundle.main.url(forResource: "Languages", withExtension: "json"), let raw = try? Data(contentsOf: u) else { return [:] }
        return parse(raw)
    }()

    static func parse(_ raw: Data) -> [String: Entry] {
        guard let all = try? JSONSerialization.jsonObject(with: raw) as? [String: [String: Any]] else { return [:] }
        var out: [String: Entry] = [:]
        for (code, e) in all {
            let names = e["names"] as? [String: String] ?? [:]
            var seen = Set<String>(), words: [String] = []
            for w in [e["native"] as? String ?? ""] + Array(names.values) + (e["aliases"] as? [String] ?? []) where !w.isEmpty {
                let f = fold(w)
                if seen.insert(f).inserted { words.append(f) }
            }
            out[code] = Entry(names: names, words: words)
        }
        return out
    }

    /// Lower case, no accents (zhōngwén = zhongwen, español = espanol), full-width letters as normal ones. Other scripts as they are.
    static func fold(_ s: String) -> String {
        var v = String.UnicodeScalarView()
        for u in s.decomposedStringWithCompatibilityMapping.unicodeScalars where !(0x300...0x36F).contains(u.value) { v.append(u) }
        return String(v).precomposedStringWithCanonicalMapping.lowercased().trimmingCharacters(in: .whitespacesAndNewlines)
    }

    /// The language's name in the language the app is shown in now, for the line under its own name.
    static func nameIn(_ code: String, ui: String, data: [String: Entry] = data) -> String? {
        guard let e = data[code] else { return nil }
        return e.names[ui] ?? e.names["en"]
    }

    /// 0: a name is exactly the query; 1: a name or one of its words starts with it; 2: it's somewhere inside; nil: no match.
    private static func rank(_ words: [String], _ q: String) -> Int? {
        var best: Int?
        let seps = CharacterSet(charactersIn: " -(),（）")
        for w in words {
            let r: Int
            if w == q { r = 0 }
            else if w.hasPrefix(q) || w.components(separatedBy: seps).contains(where: { $0.hasPrefix(q) }) { r = 1 }
            else if w.contains(q) { r = 2 }
            else { continue }
            if best == nil || r < best! { best = r }
            if best == 0 { break }
        }
        return best
    }

    /// The codes of `codes` that match `query`, best first, their own order kept among equals. An empty query keeps them all.
    /// "" (as the system is set) is only kept when the query is empty or matches what that row says (`systemLabel`).
    static func filter(_ codes: [String], query: String, systemLabel: String, data: [String: Entry] = data) -> [String] {
        let q = fold(query)
        if q.isEmpty { return codes }
        return codes.enumerated().compactMap { i, c -> (Int, Int, String)? in
            let words = c.isEmpty ? [fold(systemLabel)] : data[c]?.words ?? [fold(c)]
            return rank(words, q).map { ($0, i, c) }
        }
        .sorted { ($0.0, $0.1) < ($1.0, $1.1) }
        .map(\.2)
    }
}

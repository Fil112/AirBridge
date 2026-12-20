import Foundation
import SwiftUI
import Combine
#if os(macOS)
import AppKit
#endif

/// The app in the user's language. English is the key; the other languages are in Words.json, made from i18n/*.json, the same lists
/// for every system (tools/i18n/build.py). What has no translation yet stays English.
nonisolated func tr(_ english: String, _ with: Any?...) -> String {
    var s = Words.find(english)
    for (i, v) in with.enumerated() { s = s.replacingOccurrences(of: "{\(i)}", with: v.map { "\($0)" } ?? "") }
    return s
}

@MainActor
final class Language: ObservableObject {
    static let shared = Language()
    /// Code and own name, in the order the list shows them; "" = as the system is set.
    nonisolated static let choices: [(code: String, name: String)] = [
        ("", ""), ("en", "English"), ("hi", "हिन्दी"), ("bn", "বাংলা"), ("ta", "தமிழ்"), ("te", "తెలుగు"),
        ("mr", "मराठी"), ("gu", "ગુજરાતી"), ("kn", "ಕನ್ನಡ"), ("de", "Deutsch"), ("fr", "Français"), ("es", "Español"), ("ru", "Русский"), ("ko", "한국어"),
        ("zh-Hans", "简体中文"), ("zh-Hant", "繁體中文"), ("ar", "العربية"),
        // The spoken Arabics (ISO 639-3): only when picked here; a system set to Arabic in any country gets "ar".
        ("arz", "العربية (مصري)"), ("apc", "العربية (شامي)"), ("ary", "العربية (الدارجة)"), ("afb", "العربية (خليجي)"), ("acm", "العربية (عراقي)"),
    ]
    @Published var chosen: String = Words.chosen {
        didSet {
            #if os(macOS)
            let titles = NSApp.windows.compactMap { w in Words.key(w.title).map { (w, $0) } }
            #endif
            // In the shared Keychain: the keyboard, the share sheet and the widgets read it too.
            SharedKeychain.set(Data(chosen.utf8), service: Words.chosenKey, account: "app")
            Words.reload()
            #if os(macOS)
            for (w, key) in titles { w.title = tr(key) } // the open windows' titles change along
            #endif
        }
    }
    static func name(_ code: String) -> String { code.isEmpty ? tr("Same as the system") : choices.first { $0.code == code }?.name ?? code }
}

nonisolated enum Words {
    static let chosenKey = "AirBridge.language"
    private static let lock = NSLock()
    nonisolated(unsafe) private static var list: [String: String]?

    static var chosen: String { SharedKeychain.string(service: chosenKey, account: "app") ?? "" }

    /// Arabic, Modern Standard and spoken, reads right to left.
    static let rightToLeft: Set<String> = ["ar", "arz", "apc", "ary", "afb", "acm"]
    static var rtl: Bool { rightToLeft.contains(code) }

    static var code: String {
        let c = chosen
        let want = c.isEmpty ? system(Locale.preferredLanguages.first ?? "en") : c
        return Language.choices.contains { $0.code == want } ? want : "en"
    }

    /// The list for a system language: "de-IN" is "de"; Chinese goes by its script, or else its region ("zh-TW", "zh-HK" and
    /// "zh-MO" are Traditional, the rest Simplified).
    static func system(_ tag: String) -> String {
        let parts = tag.split(separator: "-").map(String.init)
        guard parts.first == "zh" else { return String(tag.prefix(2)) }
        if parts.contains("Hant") { return "zh-Hant" }
        if parts.contains("Hans") { return "zh-Hans" }
        return parts.contains { ["TW", "HK", "MO"].contains($0) } ? "zh-Hant" : "zh-Hans"
    }

    static func reload() { lock.lock(); list = nil; lock.unlock() }

    private static func words() -> [String: String] {
        lock.lock(); defer { lock.unlock() }
        if let list { return list }
        var d: [String: String] = [:]
        if code != "en", let u = Bundle.main.url(forResource: "Words", withExtension: "json"), let raw = try? Data(contentsOf: u),
           let all = try? JSONSerialization.jsonObject(with: raw) as? [String: [String: String]] { d = all[code] ?? [:] }
        list = d
        return d
    }

    /// The English for a text shown now (a window's title), nil when it is none of ours.
    static func key(_ shown: String) -> String? {
        let d = words()
        return d.isEmpty ? (shown.isEmpty ? nil : shown) : d.first { bare($0.value) == bare(shown) }?.key.capitalizedFirst
    }

    private static func bare(_ s: String) -> String {
        var t = s[...]
        while let c = t.last, ".…।。".contains(c) { t = t.dropLast() }
        return String(t)
    }

    static func find(_ english: String) -> String {
        let d = words()
        if d.isEmpty { return english }
        // One translation for "this PC" and "this Mac", for "Send Files…" and "Send files".
        var same = english
        for a in ["PC", "Mac", "iPhone"] { same = same.replacingOccurrences(of: "his \(a)", with: "his computer") }
        guard let t = d[bare(same).trimmingCharacters(in: .whitespaces).lowercased()] else { return english }
        if english.hasSuffix("…") { return bare(t) + "…" }
        if english.hasSuffix(".") { return t != bare(t) && !t.hasSuffix("…") ? t : bare(t) + (code == "hi" || code == "bn" ? "।" : code.hasPrefix("zh") ? "。" : ".") }
        return bare(t)
    }
}

private extension String { nonisolated var capitalizedFirst: String { prefix(1).uppercased() + dropFirst() } }

/// Draws what is in it again when the language changes.
struct LanguageRoot<Content: View>: View {
    @ObservedObject private var language = Language.shared
    @ViewBuilder let content: () -> Content
    var body: some View { content().id(language.chosen).wordsDirection() }
}

extension View {
    /// Right to left in Arabic, left to right in the other languages, whatever the system is set to. What shows where things
    /// physically are (the screen edges, a trackpad, keys) stays left to right: `.environment(\.layoutDirection, .leftToRight)`.
    func wordsDirection() -> some View { environment(\.layoutDirection, Words.rtl ? .rightToLeft : .leftToRight) }
}

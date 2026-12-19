//! Finding a language in the picker by any name it goes by: its own (中文), its name in English or in any of the app's languages
//! (Chinese, Chinesisch), and the ways people type it (zhongwen, hanyu, putonghua). The same data and the same rules on every
//! system: assets/languages.json, made from i18n/languages.json by tools/i18n/build.py.

use std::collections::{HashMap, HashSet};
use std::sync::OnceLock;

pub struct Entry {
    pub names: HashMap<String, String>,
    pub words: Vec<String>,
}

pub fn data() -> &'static HashMap<String, Entry> {
    static DATA: OnceLock<HashMap<String, Entry>> = OnceLock::new();
    DATA.get_or_init(|| parse(include_str!("../assets/languages.json")))
}

pub fn parse(json: &str) -> HashMap<String, Entry> {
    let v: serde_json::Value = serde_json::from_str(json).unwrap_or_default();
    let mut out = HashMap::new();
    for (code, e) in v.as_object().into_iter().flatten() {
        let Some(e) = e.as_object() else { continue };
        let names: HashMap<String, String> =
            e.get("names").and_then(|n| n.as_object()).map(|n| n.iter().filter_map(|(k, v)| Some((k.clone(), v.as_str()?.to_string()))).collect()).unwrap_or_default();
        let mut all: Vec<String> = e.get("native").and_then(|x| x.as_str()).map(String::from).into_iter().collect();
        all.extend(names.values().cloned());
        all.extend(e.get("aliases").and_then(|x| x.as_array()).into_iter().flatten().filter_map(|x| x.as_str().map(String::from)));
        let mut seen = HashSet::new();
        let words = all.iter().filter(|w| !w.is_empty()).map(|w| fold(w)).filter(|w| seen.insert(w.clone())).collect();
        out.insert(code.clone(), Entry { names, words });
    }
    out
}

/// Latin and pinyin letters with accents, and the letter without them. (No Unicode tables here: these are the ones language
/// names are written with; other scripts are compared as they are.)
const ACCENTED: [(&str, char); 19] = [
    ("àáâãäåāăąǎ", 'a'),
    ("çćĉċč", 'c'),
    ("ďđ", 'd'),
    ("èéêëēĕėęěẽ", 'e'),
    ("ĝğġģ", 'g'),
    ("ĥħ", 'h'),
    ("ìíîïĩīĭįıǐ", 'i'),
    ("ĵ", 'j'),
    ("ķ", 'k'),
    ("ĺļľŀł", 'l'),
    ("ñńņňŉ", 'n'),
    ("òóôõöøōŏőǒ", 'o'),
    ("ŕŗř", 'r'),
    ("śŝşšș", 's'),
    ("ţťŧțṭ", 't'),
    ("ùúûüũūŭůűųǔǖǘǚǜ", 'u'),
    ("ŵ", 'w'),
    ("ýÿŷ", 'y'),
    ("źżž", 'z'),
];

/// Lower case, no accents (zhōngwén = zhongwen, español = espanol), full-width letters as normal ones. Other scripts as they are.
pub fn fold(s: &str) -> String {
    s.to_lowercase()
        .chars()
        .filter(|c| !(0x300..=0x36f).contains(&(*c as u32)))
        .map(|c| match c as u32 {
            0xff01..=0xff5e => char::from_u32(c as u32 - 0xfee0).unwrap_or(c).to_ascii_lowercase(),
            _ => ACCENTED.iter().find(|(set, _)| set.contains(c)).map(|(_, b)| *b).unwrap_or(c),
        })
        .collect::<String>()
        .trim()
        .to_string()
}

/// The language's name in the language the app is shown in now (`ui`, as languages.json names it), for the line under its own name.
pub fn name_in(code: &str, ui: &str) -> Option<String> {
    let e = data().get(code)?;
    e.names.get(ui).or_else(|| e.names.get("en")).cloned()
}

/// The app's language as languages.json names it: the chosen one, or the desktop's ("zh" by its script or region).
pub fn ui_code(chosen: &str) -> String {
    if !chosen.is_empty() {
        return chosen.to_string();
    }
    let v = ["LC_ALL", "LC_MESSAGES", "LANG"].iter().find_map(|k| std::env::var(k).ok().filter(|v| !v.is_empty())).unwrap_or_default();
    match v.get(..2) {
        Some("zh") if ["TW", "HK", "MO", "Hant"].iter().any(|r| v.contains(r)) => "zh-Hant".into(),
        Some("zh") => "zh-Hans".into(),
        Some(l) => l.to_string(),
        None => "en".into(),
    }
}

/// 0: a name is exactly the query; 1: a name or one of its words starts with it; 2: it's somewhere inside; None: no match.
fn rank(words: &[String], q: &str) -> Option<u8> {
    let mut best: Option<u8> = None;
    for w in words {
        let r = if w == q {
            0
        } else if w.starts_with(q) || w.split([' ', '-', '(', ')', ',', '（', '）']).any(|p| p.starts_with(q)) {
            1
        } else if w.contains(q) {
            2
        } else {
            continue;
        };
        best = Some(best.map_or(r, |b| b.min(r)));
        if best == Some(0) {
            break;
        }
    }
    best
}

/// The codes that match `query`, best first, their own order kept among equals. An empty query keeps them all.
/// "" (as the system is set) is only kept when the query is empty or matches what that row says (`system_label`).
pub fn filter_in(data: &HashMap<String, Entry>, codes: &[&str], query: &str, system_label: &str) -> Vec<String> {
    let q = fold(query);
    if q.is_empty() {
        return codes.iter().map(|c| c.to_string()).collect();
    }
    let mut hits: Vec<(u8, usize, &str)> = codes
        .iter()
        .enumerate()
        .filter_map(|(i, c)| {
            let own;
            let words: &[String] = if c.is_empty() {
                own = vec![fold(system_label)];
                &own
            } else if let Some(e) = data.get(*c) {
                &e.words
            } else {
                own = vec![fold(c)];
                &own
            };
            rank(words, &q).map(|r| (r, i, *c))
        })
        .collect();
    hits.sort();
    hits.into_iter().map(|(_, _, c)| c.to_string()).collect()
}

pub fn filter(codes: &[&str], query: &str, system_label: &str) -> Vec<String> {
    filter_in(data(), codes, query, system_label)
}

#[cfg(test)]
mod tests {
    use super::*;

    const ALL: [&str; 22] = [
        "", "en", "hi", "mr", "gu", "bn", "ta", "te", "kn", "fr", "de", "es", "ru", "ko", "zh-Hans", "zh-Hant", "ar", "arz", "apc", "ary", "afb", "acm",
    ];

    fn find(q: &str) -> Vec<String> {
        filter(&ALL, q, "Same as the system")
    }

    #[test]
    fn every_name_a_language_goes_by() {
        for q in ["chinese", "Chinese", "zhongwen", "zhōngwén", "中文", "汉语", "hanyu", "hànyǔ", "Chinesisch"] {
            assert_eq!(find(q), ["zh-Hans", "zh-Hant"], "{q}");
        }
        assert_eq!(find("putonghua"), ["zh-Hans"]);
        assert_eq!(find("guoyu"), ["zh-Hant"]);
        for q in ["arab", "Arabic", "عربي", "العربية", "arabiyya", "Arabisch", "arabe", "árabe", "арабский", "अरबी", "아랍어", "阿拉伯语"] {
            assert_eq!(find(q), ["ar", "arz", "apc", "ary", "afb", "acm"], "{q}");
        }
        for (q, code) in [("masri", "arz"), ("مصري", "arz"), ("shami", "apc"), ("شامي", "apc"), ("darija", "ary"), ("الدارجة", "ary"), ("khaleeji", "afb"), ("خليجي", "afb"), ("iraqi", "acm"), ("عراقي", "acm")] {
            assert_eq!(find(q), [code], "{q}");
        }
        assert_eq!(find("deu")[0], "de");
        assert_eq!(find("espanol"), ["es"]);
        assert_eq!(find("ESPAÑOL"), ["es"]);
        assert_eq!(find("हिंदी"), ["hi"]);
        assert_eq!(find("hangul"), ["ko"]);
        assert_eq!(find("hangugeo"), ["ko"]);
        assert_eq!(find("ｇｅｒｍａｎ")[0], "de");
        assert_eq!(find("same as"), [""]);
        assert!(find("qxzvbn").is_empty());
        assert_eq!(find(" "), ALL.map(String::from));
    }

    #[test]
    fn the_name_under_each_language() {
        assert_eq!(name_in("zh-Hans", "de").as_deref(), Some("Chinesisch (vereinfacht)"));
        assert_eq!(name_in("ar", "en").as_deref(), Some("Arabic"));
    }
}

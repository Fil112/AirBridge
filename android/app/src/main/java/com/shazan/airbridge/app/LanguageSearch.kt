package com.shazan.airbridge.app

import android.content.Context
import org.json.JSONObject
import java.text.Normalizer

/**
 * Finding a language in the picker by any name it goes by: its own (中文), its name in English or in any of the app's
 * languages (Chinese, Chinesisch), and the ways people type it (zhongwen, hanyu, putonghua). The same data and the same rules
 * as on every other system: assets/languages.json, made from i18n/languages.json by tools/i18n/build.py.
 */
object LanguageSearch {
    internal class Entry(val names: Map<String, String>, val words: List<String>)

    @Volatile private var data: Map<String, Entry>? = null

    private fun load(ctx: Context): Map<String, Entry> {
        data?.let { return it }
        val out = try {
            parse(ctx.assets.open("languages.json").bufferedReader().use { it.readText() })
        } catch (_: Exception) {
            emptyMap()
        }
        data = out
        return out
    }

    internal fun parse(json: String): Map<String, Entry> {
        val out = HashMap<String, Entry>()
        val o = JSONObject(json)
        run {
            for (code in o.keys()) {
                val e = o.getJSONObject(code)
                val names = HashMap<String, String>()
                e.optJSONObject("names")?.let { n -> for (k in n.keys()) names[k] = n.getString(k) }
                val words = ArrayList<String>()
                words += e.optString("native")
                words += names.values
                e.optJSONArray("aliases")?.let { a -> for (i in 0 until a.length()) words += a.getString(i) }
                out[code] = Entry(names, words.filter { it.isNotBlank() }.map(::fold).distinct())
            }
        }
        return out
    }

    /** Lower case, no accents (zhōngwén = zhongwen, español = espanol), full-width letters as normal ones. Other scripts as they are. */
    fun fold(s: String): String {
        val d = Normalizer.normalize(s, Normalizer.Form.NFKD).replace(Regex("[\\u0300-\\u036f]"), "")
        return Normalizer.normalize(d, Normalizer.Form.NFC).lowercase().trim()
    }

    /** The language's name in the language the app is shown in now, for the line under its own name. */
    fun nameIn(ctx: Context, code: String, ui: String): String? {
        val e = load(ctx)[code] ?: return null
        return e.names[ui] ?: e.names["en"]
    }

    /** 0: a name is exactly the query; 1: a name or one of its words starts with it; 2: it's somewhere inside; null: no match. */
    private fun rank(words: List<String>, q: String): Int? {
        var best: Int? = null
        for (w in words) {
            val r = when {
                w == q -> 0
                w.startsWith(q) || w.split(' ', '-', '(', ')', ',', '（', '）').any { it.startsWith(q) } -> 1
                w.contains(q) -> 2
                else -> continue
            }
            if (best == null || r < best) best = r
            if (best == 0) break
        }
        return best
    }

    /**
     * The tags of [choices] that match [query], best first, the list's own order kept among equals. Empty query: all of them.
     * "" (as the phone is set) is only kept when the query is empty, or matches what the row says ([systemLabel]).
     */
    fun filter(ctx: Context, choices: List<String>, query: String, systemLabel: String): List<String> =
        filterIn(load(ctx), choices, query, systemLabel)

    internal fun filterIn(all: Map<String, Entry>, choices: List<String>, query: String, systemLabel: String): List<String> {
        val q = fold(query)
        if (q.isEmpty()) return choices
        return choices.mapIndexedNotNull { i, tag ->
            val words = if (tag.isEmpty()) listOf(fold(systemLabel)) else all[tag]?.words ?: listOf(fold(tag))
            rank(words, q)?.let { Triple(it, i, tag) }
        }.sortedWith(compareBy({ it.first }, { it.second })).map { it.third }
    }
}

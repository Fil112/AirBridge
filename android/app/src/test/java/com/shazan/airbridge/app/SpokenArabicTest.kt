package com.shazan.airbridge.app

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * The spoken Arabics' own texts (res/values-b+<code>/, made by tools/i18n/build.py from values-ar and i18n/android/<code>.json).
 * Android never falls back from one language to another for resources, so each must have everything Modern Standard Arabic
 * has, with the Modern Standard text wherever the dialect says nothing of its own, and never English.
 */
class SpokenArabicTest {
    private val codes = listOf("arz", "apc", "ary", "afb", "acm")
    private val item = Regex("""<(string|plurals) name="([^"]+)"[^>]*>(.*?)</\1>""", RegexOption.DOT_MATCHES_ALL)

    private fun texts(folder: String): Map<String, String> =
        File("src/main/res/$folder").listFiles { f -> f.name.endsWith(".xml") }.orEmpty()
            .flatMap { f -> item.findAll(f.readText()).map { it.groupValues[2] to it.groupValues[3] } }.toMap()

    private fun formats(s: String) = Regex("%(\\d\\$)?[sdf]").findAll(s).map { it.value }.sorted().toList()

    @Test fun everyTextOfModernStandardArabicIsThere() {
        val ar = texts("values-ar")
        assertTrue(ar.size > 700)
        for (code in codes) {
            val d = texts("values-b+$code")
            assertEquals(code, ar.keys, d.keys)
            for ((name, t) in d) assertEquals("$code $name", formats(ar.getValue(name)), formats(t))
        }
    }

    @Test fun whatADialectDoesNotSayDifferentlyIsModernStandardArabic() {
        val ar = texts("values-ar")
        for (code in codes) {
            val own = JSONObject(File("../../i18n/android/$code.json").readText()).keys().asSequence().toSet()
            assertTrue(code, own.size > 200)
            val d = texts("values-b+$code")
            for ((name, t) in d) if (name !in own) assertEquals("$code $name", ar[name], t)
            // Its own texts are in it (a few, such as Android's menu names, are rightly the same as Modern Standard Arabic).
            assertTrue(code, own.count { d[it] != ar[it] } > 150)
            assertNotEquals(code, ar["pizza_title"], d["pizza_title"])
        }
    }
}

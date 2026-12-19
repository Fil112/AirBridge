package com.shazan.airbridge.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** The language picker's search, on the real data (assets/languages.json) and every language the apps will have. */
class LanguageSearchTest {
    private val data = LanguageSearch.parse(File("src/main/assets/languages.json").readText())
    private val all = listOf("", "en", "hi", "mr", "gu", "bn", "ta", "te", "kn", "fr", "de", "es", "ru", "ko", "zh-Hans", "zh-Hant", "ar")
    private fun find(q: String) = LanguageSearch.filterIn(data, all, q, "Same as the phone")

    @Test fun emptyShowsEverythingInOrder() = assertEquals(all, find("  "))

    @Test fun chineseByEveryName() {
        for (q in listOf("chinese", "Chinese", "zhongwen", "zhōngwén", "中文", "汉语", "漢語", "hanyu", "hànyǔ", "mandarin", "Chinesisch", "chinois")) {
            assertEquals(q, listOf("zh-Hans", "zh-Hant"), find(q))
        }
        assertEquals(listOf("zh-Hans"), find("putonghua")) // the mainland word
        assertEquals(listOf("zh-Hant"), find("guoyu")) // the Taiwan one
        assertEquals(listOf("zh-Hant"), find("繁體"))
        assertEquals(listOf("zh-Hans"), find("简体"))
    }

    @Test fun arabic() {
        for (q in listOf("arab", "Arabic", "عربي", "العربية", "arabiyya", "al-arabiya", "Arabisch")) assertEquals(q, listOf("ar"), find(q))
    }

    @Test fun others() {
        assertEquals("deu", "de", find("deu").first())
        assertEquals("espanol", listOf("es"), find("espanol"))
        assertEquals("ESPAÑOL", listOf("es"), find("ESPAÑOL"))
        assertEquals("francais", listOf("fr"), find("francais"))
        assertEquals("हिंदी", listOf("hi"), find("हिंदी"))
        assertEquals("हिन्दी", "hi", find("हिन्दी").first())
        assertEquals("hindi", "hi", find("hindi").first())
        assertEquals("hangul", listOf("ko"), find("hangul"))
        assertEquals("hangugeo", listOf("ko"), find("hangugeo"))
        assertEquals("한국어", listOf("ko"), find("한국어"))
        assertEquals("russkiy", listOf("ru"), find("russkiy"))
        assertEquals("bangla", listOf("bn"), find("bangla"))
        assertEquals("ｇｅｒｍａｎ", "de", find("ｇｅｒｍａｎ").first()) // full-width letters
    }

    @Test fun exactAndPrefixComeFirst() {
        // "eng" starts English but is only inside Bengali: English comes first.
        val r = find("eng")
        assertEquals("en", r.first())
        assertTrue(r.indexOf("bn") > r.indexOf("en"))
    }

    @Test fun nothing() = assertTrue(find("qxzvbn").isEmpty())

    @Test fun systemRowByWhatItSays() = assertEquals(listOf(""), find("same as"))
}

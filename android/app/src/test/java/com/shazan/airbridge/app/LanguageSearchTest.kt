package com.shazan.airbridge.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** The language picker's search, on the real data (assets/languages.json) and every language the apps will have. */
class LanguageSearchTest {
    private val data = LanguageSearch.parse(File("src/main/assets/languages.json").readText())
    private val all = listOf("", "en", "hi", "mr", "gu", "bn", "ta", "te", "kn", "fr", "de", "es", "ru", "ko", "zh-Hans", "zh-Hant", "ar", "arz", "apc", "ary", "afb", "acm")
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

    private val arabics = listOf("ar", "arz", "apc", "ary", "afb", "acm")

    /** Any name of Arabic brings up all of them: Modern Standard first, then Egyptian, Levantine, Maghrebi, Gulf, Iraqi. */
    @Test fun arabicByEveryNameBringsUpEveryArabic() {
        for (q in listOf("arab", "Arab", "arabic", "Arabic", "arabi", "arabiyya", "al-arabiya", "عربي", "العربية",
            "Arabisch", "arabe", "árabe", "арабский", "अरबी", "아랍어", "阿拉伯语", "阿拉伯文")) {
            assertEquals(q, arabics, find(q))
        }
    }

    @Test fun eachSpokenArabicByItsOwnNames() {
        for (q in listOf("masri", "masry", "مصري", "egyptian")) assertEquals(q, listOf("arz"), find(q))
        for (q in listOf("shami", "shaami", "شامي", "levantine", "lebanese")) assertEquals(q, listOf("apc"), find(q))
        for (q in listOf("darija", "darja", "الدارجة", "maghrebi", "moroccan")) assertEquals(q, listOf("ary"), find(q))
        for (q in listOf("khaleeji", "khaliji", "خليجي", "gulf", "saudi")) assertEquals(q, listOf("afb"), find(q))
        for (q in listOf("iraqi", "3iraqi", "عراقي", "mesopotamian")) assertEquals(q, listOf("acm"), find(q))
        assertEquals(listOf("arz", "apc"), find("ammiya")) // the word for a spoken Arabic in Egypt and the Levant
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

package com.shazan.airbridge.control.accessibility

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** How PIN keys show up to accessibility on different phones (#45). */
class KeyDigitTest {
    @Test fun vivoKeyText() = assertEquals("7", keyDigit("7", null))

    @Test fun stockAndSamsungDescriptions() {
        assertEquals("2", keyDigit(null, "2 ABC"))
        assertEquals("2", keyDigit(null, "2, ABC"))
        assertEquals("9", keyDigit(null, "9WXYZ"))
        assertEquals("0", keyDigit(null, "0 +"))
        assertEquals("1", keyDigit(" 1 ", null))
    }

    @Test fun lettersInOtherScripts() = assertEquals("5", keyDigit(null, "5 ЙКЛ"))

    @Test fun notAKey() {
        assertNull(keyDigit("10:42", null))
        assertNull(keyDigit("12", null))
        assertNull(keyDigit(null, "Emergency call"))
        assertNull(keyDigit("", null))
        assertNull(keyDigit(null, null))
        assertNull(keyDigit("3 new messages", null))
    }
}

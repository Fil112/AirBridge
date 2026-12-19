package com.shazan.airbridge.app

import android.app.UiModeManager
import android.content.Context
import android.content.pm.PackageManager
import android.content.res.Configuration

/**
 * Android TV / Google TV (#52). There AirBridge is a device the computers drive: their mouse and keyboard on the TV, files,
 * links and the clipboard, its screen in a window. What only makes sense on a phone (calls, the phone's notifications on the
 * computers, unlocking it with Touch ID, using it as a trackpad, the floating bubble, pausing for UPI apps) is left out, and
 * the screens are used with a remote. Also covers devices without a phone line or a camera, whatever they are.
 */
object Tv {
    @Volatile private var cached: Boolean? = null

    fun isTv(ctx: Context): Boolean = cached ?: run {
        val ui = ctx.getSystemService(UiModeManager::class.java)?.currentModeType == Configuration.UI_MODE_TYPE_TELEVISION
        val pm = ctx.packageManager
        val tv = ui || pm.hasSystemFeature(PackageManager.FEATURE_LEANBACK) || pm.hasSystemFeature("android.software.leanback_only")
        cached = tv
        tv
    }

    /** A phone line: calls on the computer are only possible with one. */
    fun hasTelephony(ctx: Context): Boolean = !isTv(ctx) && ctx.packageManager.hasSystemFeature(PackageManager.FEATURE_TELEPHONY)

    /** A camera to scan a QR code with. */
    fun hasCamera(ctx: Context): Boolean = ctx.packageManager.hasSystemFeature(PackageManager.FEATURE_CAMERA_ANY)
}

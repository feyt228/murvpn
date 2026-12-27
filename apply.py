import pathlib, re
base = pathlib.Path("V2rayNG/app/src/main/java/com/v2ray/ang/ui/mobile")

def sub(path, old, new):
    p = base / path
    s = p.read_text()
    assert s.count(old) == 1, f"{path}: не найдено {old!r}"
    p.write_text(s.replace(old, new))

(base / "compose/Custom.kt").write_text(r'''package com.v2ray.ang.ui.mobile.compose

import android.net.TrafficStats
import android.os.Process
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.Crossfade
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.RectangleShape
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.graphics.toArgb
import androidx.compose.foundation.selection.selectable
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.v2ray.ang.extension.toTrafficString
import com.v2ray.ang.handler.MmkvManager
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlinx.coroutines.delay

class Palette(val name: String, val dark: Boolean, bg: Long, card: Long, accent: Long, text: Long, selected: Long) {
    val bg = Color(bg)
    val card = Color(card)
    val accent = Color(accent)
    val text = Color(text)
    val selected = Color(selected)
    fun scheme(accent: Color = this.accent): ColorScheme = (if (dark) darkColorScheme() else lightColorScheme()).copy(
        primary = accent, onPrimary = bg, secondary = accent, onSecondary = bg,
        primaryContainer = selected, onPrimaryContainer = text,
        secondaryContainer = selected, onSecondaryContainer = text,
        background = bg, onBackground = text, surface = bg, onSurface = text,
        surfaceVariant = card, onSurfaceVariant = text.copy(alpha = 0.7f),
        surfaceContainerLowest = bg, surfaceContainerLow = card, surfaceContainer = card,
        surfaceContainerHigh = card, surfaceContainerHighest = card,
        outline = accent.copy(alpha = 0.6f), outlineVariant = selected
    )
}

val palettes = listOf(
    Palette("Ночная синяя", true, 0xFF17163D, 0xFF25245A, 0xFF7C74FF, 0xFFF2F1FF, 0xFF353383),
    Palette("AMOLED", true, 0xFF000000, 0xFF101010, 0xFFE8E8E8, 0xFFF5F5F5, 0xFF262626),
    Palette("Коричневая пастель", false, 0xFFF1E7DD, 0xFFE4D3C3, 0xFF8C6650, 0xFF3D2B21, 0xFFD5BBA4),
    Palette("Розовая", false, 0xFFFFEEF3, 0xFFFFDCE6, 0xFFC4517A, 0xFF4A1F2F, 0xFFFFC1D4),
    Palette("Пастельно-зелёная", false, 0xFFEDF6EC, 0xFFDAEBD8, 0xFF4F8A62, 0xFF1F3527, 0xFFBDDDBB),
    Palette("Пастельно-оранжевая", false, 0xFFFFF0E4, 0xFFFFDFC7, 0xFFC96F35, 0xFF4A2914, 0xFFFFC89F),
    Palette("Лавандовая", false, 0xFFF3EFFB, 0xFFE5DCF5, 0xFF7759B5, 0xFF2D2148, 0xFFD2C2EE),
    Palette("Мятная ночь", true, 0xFF0F2224, 0xFF183336, 0xFF6FD6BD, 0xFFE3F6F1, 0xFF22484A),
    Palette("Океан", true, 0xFF0B1E33, 0xFF12314F, 0xFF4FB3FF, 0xFFE6F2FF, 0xFF1D4870),
    Palette("Вишнёвая ночь", true, 0xFF22101A, 0xFF371A2A, 0xFFFF6F91, 0xFFFFE9EF, 0xFF522640),
    Palette("Лесная", true, 0xFF101C14, 0xFF1B2E21, 0xFF8FCB7B, 0xFFEAF5E6, 0xFF2A4732),
    Palette("Закат", true, 0xFF2A1630, 0xFF422045, 0xFFFF9A5A, 0xFFFFEDE2, 0xFF5F2D55),
    Palette("Шоколад", true, 0xFF1E1410, 0xFF30211A, 0xFFD9A273, 0xFFF6E9DF, 0xFF493228),
    Palette("Персиковая", false, 0xFFFFF3EE, 0xFFFFE2D6, 0xFFD96C55, 0xFF4A231B, 0xFFFFCBB8),
    Palette("Небесная", false, 0xFFEEF6FD, 0xFFDCEBFA, 0xFF3C7CC0, 0xFF172F47, 0xFFC1DBF5),
    Palette("Ванильная", false, 0xFFFFFAEB, 0xFFFAF0CF, 0xFF9C7A22, 0xFF3B300F, 0xFFF2E2A6)
)

val accentChoices = listOf(0xFF7C74FF, 0xFFFF4F8B, 0xFFE0662F, 0xFF2E9E5B, 0xFF1E88E5, 0xFF9B5CFF, 0xFF00A99D, 0xFFD43C3C).map { Color(it) }

object Look {
    private fun load(key: String, def: Int) = MmkvManager.decodeSettingsString(key, def.toString())?.toIntOrNull() ?: def
    var theme by mutableIntStateOf(load("look_theme", 0).coerceIn(-1, palettes.lastIndex))
    var confirmOff by mutableIntStateOf(load("look_confirm", 0))
    fun setConfirm(on: Boolean) { confirmOff = if (on) 1 else 0; MmkvManager.encodeSettings("look_confirm", confirmOff.toString()) }
    var seed by mutableIntStateOf(load("look_seed", 0))
    var mode by mutableIntStateOf(load("look_mode", 0).coerceIn(0, 2))
    var mine by mutableIntStateOf(load("look_mine", 0))
    var pinned by mutableStateOf(MmkvManager.decodeSettingsString("look_pinned", "") ?: "")
    fun pin(id: String) { pinned = if (pinned == id) "" else id; MmkvManager.encodeSettings("look_pinned", pinned) }
    var snow by mutableIntStateOf(load("look_snow", 1))
    fun setSnow(on: Boolean) { snow = if (on) 1 else 0; MmkvManager.encodeSettings("look_snow", snow.toString()) }
    var style by mutableIntStateOf(load("look_style", 0).coerceIn(0, 3))
    fun pickStyle(i: Int) { style = i; MmkvManager.encodeSettings("look_style", i.toString()) }
    var closed by mutableStateOf(MmkvManager.decodeSettingsString("look_closed", "") ?: "")
    fun isOpen(id: String) = id !in closed.split(",")
    fun setOpen(ids: List<String>, open: Boolean) {
        val set = closed.split(",").filter { it.isNotEmpty() }.toMutableSet()
        if (open) set.removeAll(ids.toSet()) else set.addAll(ids)
        closed = set.joinToString(",")
        MmkvManager.encodeSettings("look_closed", closed)
    }
    fun select(i: Int) { theme = i; MmkvManager.encodeSettings("look_theme", i.toString()) }
    fun pickSeed(argb: Int) { seed = argb; MmkvManager.encodeSettings("look_seed", argb.toString()) }
    fun pickMode(i: Int) { mode = i; MmkvManager.encodeSettings("look_mode", i.toString()); select(-1) }
    fun showMine(on: Boolean) { mine = if (on) 1 else 0; MmkvManager.encodeSettings("look_mine", mine.toString()) }
}

@Composable
fun Pill(selected: Boolean, text: String, onClick: () -> Unit) {
    val corner by animateDpAsState(
        if (selected) 12.dp else 24.dp,
        spring(dampingRatio = 0.45f, stiffness = Spring.StiffnessMediumLow), label = "pill"
    )
    FilterChip(
        selected = selected,
        onClick = onClick,
        label = { Text(if (selected) "✓ $text" else text) },
        modifier = Modifier.height(40.dp),
        shape = RoundedCornerShape(corner.coerceAtLeast(0.dp))
    )
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun QuickSettings(running: Boolean) {
    val items = listOf(
        "Автозапуск" to com.v2ray.ang.AppConfig.PREF_IS_BOOTED,
        "По приложениям" to com.v2ray.ang.AppConfig.PREF_PER_APP_PROXY,
        "Фрагментация" to com.v2ray.ang.AppConfig.PREF_FRAGMENT_ENABLED,
        "IPv6" to com.v2ray.ang.AppConfig.PREF_IPV6_ENABLED
    )
    var changed by remember(running) { mutableStateOf(false) }
    FlowRow(
        Modifier.fillMaxWidth().padding(horizontal = 16.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally)
    ) {
        items.forEach { (name, key) ->
            var on by remember { mutableStateOf(MmkvManager.decodeSettingsBool(key, false)) }
            Pill(on, name) {
                on = !on
                MmkvManager.encodeSettings(key, on)
                changed = true
            }
        }
    }
    if (running && changed) Text("Применится после переподключения", Modifier.fillMaxWidth().padding(horizontal = 16.dp), fontSize = 12.sp)
}

@Composable
fun Hero(running: Boolean, server: String, status: String, onToggle: () -> Unit, onCheck: () -> Unit) {
    var seconds by remember { mutableLongStateOf(0L) }
    var down by remember { mutableLongStateOf(0L) }
    var up by remember { mutableLongStateOf(0L) }
    LaunchedEffect(running) {
        seconds = 0; down = 0; up = 0
        if (!running) return@LaunchedEffect
        var start = MmkvManager.decodeSettingsString("look_start", "0")?.toLongOrNull() ?: 0L
        if (start == 0L) {
            start = System.currentTimeMillis()
            MmkvManager.encodeSettings("look_start", start.toString())
        }
        val uid = Process.myUid()
        var rx = TrafficStats.getUidRxBytes(uid)
        var tx = TrafficStats.getUidTxBytes(uid)
        while (true) {
            seconds = (System.currentTimeMillis() - start) / 1000
            delay(1000)
            val newRx = TrafficStats.getUidRxBytes(uid)
            val newTx = TrafficStats.getUidTxBytes(uid)
            down = (newRx - rx).coerceAtLeast(0)
            up = (newTx - tx).coerceAtLeast(0)
            rx = newRx
            tx = newTx
        }
    }
    val c = MaterialTheme.colorScheme
    val inner by animateColorAsState(if (running) c.primary else c.surfaceContainer, spring(stiffness = Spring.StiffnessLow), label = "inner")
    val ink by animateColorAsState(if (running) c.onPrimary else c.primary, spring(stiffness = Spring.StiffnessLow), label = "ink")
    val pulse by rememberInfiniteTransition(label = "pulse").animateFloat(
        0f, 1f, infiniteRepeatable(tween(2000, easing = LinearEasing)), label = "p"
    )
    val radii = when (Look.style) {
        1 -> 52.dp to 78.dp
        2 -> 0.dp to 28.dp
        3 -> 12.dp to 44.dp
        else -> 78.dp to 44.dp
    }
    val corner by animateDpAsState(
        if (running) radii.second else radii.first,
        spring(dampingRatio = 0.4f, stiffness = Spring.StiffnessLow), label = "morph"
    )
    val shape = RoundedCornerShape(corner.coerceAtLeast(0.dp))
    val pop = remember { Animatable(1f) }
    var last by remember { mutableStateOf(running) }
    LaunchedEffect(running) {
        if (last != running) {
            last = running
            pop.animateTo(1.14f, spring(stiffness = Spring.StiffnessMedium))
        }
        pop.animateTo(1f, spring(dampingRatio = 0.3f, stiffness = Spring.StiffnessLow))
    }
    var ask by remember { mutableStateOf(false) }
    if (ask) AlertDialog(
        onDismissRequest = { ask = false },
        title = { Text("Отключить VPN?") },
        text = { Text("Трафик пойдёт напрямую, без туннеля.") },
        confirmButton = {
            Button(onClick = {
                ask = false
                MmkvManager.encodeSettings("look_start", "0")
                onToggle()
            }) { Text("Отключить") }
        },
        dismissButton = { TextButton(onClick = { ask = false }) { Text("Отмена") } }
    )
    val source = remember { MutableInteractionSource() }
    val pressed by source.collectIsPressedAsState()
    val press by animateFloatAsState(if (pressed) 0.92f else 1f, spring(dampingRatio = 0.45f), label = "press")
    Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(Modifier.size(224.dp), contentAlignment = Alignment.Center) {
            for (i in 0..1) Box(
                Modifier.size(156.dp).graphicsLayer {
                    val p = (pulse + i * 0.5f) % 1f
                    scaleX = if (running) 1f + 0.42f * p else 1.18f + 0.18f * i
                    scaleY = scaleX
                    alpha = if (running) 0.35f * (1f - p) else 0.06f
                }.background(c.primary, shape)
            )
            Column(
                Modifier.size(156.dp)
                    .graphicsLayer { scaleX = press * pop.value; scaleY = press * pop.value }
                    .clip(shape).background(inner).border(if (Look.style == 2) 7.dp else 3.dp, c.primary, shape)
                    .clickable(interactionSource = source, indication = null) {
                        if (running && Look.confirmOff == 1) ask = true else {
                            MmkvManager.encodeSettings("look_start", "0")
                            onToggle()
                        }
                    },
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                Canvas(Modifier.size(44.dp)) {
                    val w = 4.dp.toPx()
                    drawArc(ink, -60f, 300f, false, Offset(w, w), Size(size.width - 2 * w, size.height - 2 * w), style = Stroke(w, cap = StrokeCap.Round))
                    drawLine(ink, Offset(size.width / 2, 0f), Offset(size.width / 2, size.height / 2), w, StrokeCap.Round)
                }
                Spacer(Modifier.height(8.dp))
                Crossfade(running, animationSpec = tween(600), label = "text") { on ->
                    Text(if (on) "Подключено" else "Подключить", color = ink, fontWeight = FontWeight.Bold)
                }
            }
        }
        Text(server, fontWeight = FontWeight.Bold, fontSize = 17.sp)
        AnimatedVisibility(running) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text("%02d:%02d:%02d".format(seconds / 3600, seconds / 60 % 60, seconds % 60), fontSize = 22.sp)
                Text("↓ ${down.toTrafficString()}/с    ↑ ${up.toTrafficString()}/с", fontSize = 13.sp, color = c.primary)
            }
        }
        TextButton(onClick = onCheck) { Text(status, maxLines = 2) }
        QuickSettings(running)
    }
}

val styleNames = listOf("Классика", "Material You", "Пиксельный", "Needy (ретро-окна)")
private val needyPalette = Palette("Needy", false, 0xFFEFCFEF, 0xFFFDF8FD, 0xFF4D23CD, 0xFF2E147F, 0xFF90F3E1)

// Тон по шкале L* (как в Material 3): контраст зависит от тона, поэтому читается любой HEX
fun tone(source: Color, t: Float, chroma: Float = 1f): Color {
    val hsv = FloatArray(3)
    android.graphics.Color.colorToHSV(source.toArgb(), hsv)
    val sat = if (hsv[1] < 0.05f) 0f else 0.6f * chroma
    val goal = if (t > 8f) Math.pow((t + 16.0) / 116.0, 3.0).toFloat() else t / 903.3f
    var lo = 0f
    var hi = 1f
    repeat(18) {
        val mid = (lo + hi) / 2
        if (Color.hsl(hsv[0], sat, mid).luminance() < goal) lo = mid else hi = mid
    }
    return Color.hsl(hsv[0], sat, hi)
}

private fun seedPalette(seed: Color, dark: Boolean): Palette {
    fun t(light: Float, night: Float, chroma: Float) = tone(seed, if (dark) night else light, chroma).toArgb().toLong() and 0xFFFFFFFFL
    return Palette("Material", dark, t(98f, 6f, 0.15f), t(94f, 12f, 0.2f), t(40f, 80f, 1f), t(10f, 90f, 0.1f), t(90f, 30f, 0.8f))
}

@Composable
fun styledScheme(): Pair<ColorScheme, Boolean> {
    val seed = if (Look.seed != 0) Color(Look.seed) else null
    val systemDark = isSystemInDarkTheme()
    val modeDark = if (Look.mode == 0) systemDark else Look.mode == 2
    if (Look.style == 1 && android.os.Build.VERSION.SDK_INT >= 31) {
        val context = androidx.compose.ui.platform.LocalContext.current
        val scheme = if (modeDark) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
        if (seed == null) return scheme to modeDark
        val main = tone(seed, if (modeDark) 80f else 40f)
        val box = tone(seed, if (modeDark) 30f else 90f)
        val onBox = tone(seed, if (modeDark) 90f else 10f)
        return scheme.copy(
            primary = main, onPrimary = tone(seed, if (modeDark) 20f else 100f), secondary = main,
            primaryContainer = box, onPrimaryContainer = onBox,
            secondaryContainer = box, onSecondaryContainer = onBox,
            outline = main, outlineVariant = box
        ) to modeDark
    }
    val palette = when {
        Look.style == 3 -> needyPalette
        Look.theme < 0 -> seedPalette(seed ?: Color(0xFF6750A4), modeDark)
        else -> palettes[Look.theme]
    }
    if (seed == null) return palette.scheme() to palette.dark
    fun Color.long() = toArgb().toLong() and 0xFFFFFFFFL
    val tinted = Palette(
        palette.name, palette.dark, palette.bg.long(), palette.card.long(),
        tone(seed, if (palette.dark) 80f else 40f).long(), palette.text.long(),
        tone(seed, if (palette.dark) 30f else 90f).long()
    )
    return tinted.scheme() to palette.dark
}

fun styledTypography(): Typography {
    val base = Typography()
    if (Look.style < 2) return base
    fun TextStyle.mono() = copy(fontFamily = FontFamily.Monospace)
    return base.copy(
        headlineSmall = base.headlineSmall.mono(), titleLarge = base.titleLarge.mono(),
        titleMedium = base.titleMedium.mono(), bodyLarge = base.bodyLarge.mono(),
        bodyMedium = base.bodyMedium.mono(), bodySmall = base.bodySmall.mono(),
        labelLarge = base.labelLarge.mono(), labelMedium = base.labelMedium.mono(),
        labelSmall = base.labelSmall.mono()
    )
}

private fun cardShape(): Shape = when (Look.style) {
    1 -> RoundedCornerShape(32.dp)
    2 -> RectangleShape
    3 -> RoundedCornerShape(4.dp)
    else -> RoundedCornerShape(28.dp)
}

private fun buttonShape(): Shape = when (Look.style) {
    1 -> RoundedCornerShape(52.dp)
    2 -> RectangleShape
    3 -> RoundedCornerShape(12.dp)
    else -> CircleShape
}

@Composable
fun Snow() {
    // x, начальная высота, скорость, радиус, фаза покачивания
    val flakes = remember { List(70) { FloatArray(5) { kotlin.random.Random.nextFloat() } } }
    var time by remember { mutableFloatStateOf(0f) }
    LaunchedEffect(Unit) {
        val start = withFrameNanos { it }
        while (true) withFrameNanos { time = (it - start) / 1_000_000_000f }
    }
    val color = if (MaterialTheme.colorScheme.background.luminance() < 0.5f) Color.White else MaterialTheme.colorScheme.primary
    Canvas(Modifier.fillMaxSize()) {
        flakes.forEach { f ->
            val y = (f[1] + time * (0.03f + f[2] * 0.06f)) % 1f
            val sway = kotlin.math.sin(time * (0.5f + f[2]) + f[4] * 6.28f) * 14.dp.toPx()
            drawCircle(color.copy(alpha = 0.2f + f[3] * 0.35f), (1.2f + f[3] * 2.3f).dp.toPx(), Offset(f[0] * size.width + sway, y * size.height))
        }
    }
}

@Composable
fun ColorScheme.smooth(): ColorScheme {
    @Composable
    fun fade(c: Color) = animateColorAsState(c, tween(500), label = "theme").value
    return copy(
        primary = fade(primary), background = fade(background), surface = fade(surface),
        onSurface = fade(onSurface), onBackground = fade(onBackground),
        surfaceContainer = fade(surfaceContainer), primaryContainer = fade(primaryContainer)
    )
}

@Composable
fun SubscriptionMenuItems(onClose: () -> Unit, onDeleted: () -> Unit) {
    // подписка выбранного сервера
    val id = MmkvManager.getSelectServer()?.let { MmkvManager.decodeServerConfig(it)?.subscriptionId } ?: return
    val sub = MmkvManager.decodeSubscription(id) ?: return
    if (sub.url.isBlank()) return
    var sure by remember { mutableStateOf(false) }
    val name = sub.usageInfo?.title ?: sub.remarks
    DropdownMenuItem(
        text = { Text((if (Look.pinned == id) "Открепить «" else "Закрепить «") + name + "»") },
        onClick = { Look.pin(id); onClose() }
    )
    DropdownMenuItem(
        text = { Text(if (sure) "Нажмите ещё раз для удаления" else "Удалить «$name»") },
        onClick = {
            if (!sure) sure = true else {
                MmkvManager.removeSubscription(id)
                onClose()
                onDeleted()
            }
        }
    )
}

@Composable
fun ThemeItem() {
    var themes by remember { mutableStateOf(false) }
    NavigationDrawerItem(
        label = { Text("Оформление") },
        icon = { Text("🎨") },
        selected = false,
        onClick = { themes = true },
        modifier = Modifier.padding(NavigationDrawerItemDefaults.ItemPadding)
    )
    if (themes) AlertDialog(
        onDismissRequest = { themes = false },
        confirmButton = { TextButton(onClick = { themes = false }) { Text("Готово") } },
        title = { Text("Оформление") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Режим", fontWeight = FontWeight.Bold)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf("Система", "Светлая", "Тёмная").forEachIndexed { i, name ->
                        Pill(Look.theme < 0 && Look.mode == i, name) { Look.pickMode(i) }
                    }
                }
                Text("Акцентный цвет", fontWeight = FontWeight.Bold)
                TextButton(onClick = { Look.pickSeed(0) }) { Text(if (Look.seed == 0) "✓ Как в теме" else "Как в теме") }
                accentChoices.chunked(4).forEach { line ->
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        line.forEach { color ->
                            val on = Look.seed == color.toArgb()
                            Box(
                                Modifier.size(48.dp).clip(CircleShape).background(color)
                                    .selectable(selected = on, onClick = { Look.pickSeed(color.toArgb()) }),
                                contentAlignment = Alignment.Center
                            ) { if (on) Text("✓", color = if (color.luminance() > 0.18f) Color.Black else Color.White) }
                        }
                    }
                }
                var hex by remember { mutableStateOf(if (Look.seed == 0) "" else "#%06X".format(Look.seed and 0xFFFFFF)) }
                val digits = hex.removePrefix("#")
                val valid = digits.matches(Regex("[0-9a-fA-F]{6}"))
                OutlinedTextField(
                    value = hex,
                    onValueChange = { value ->
                        hex = value.take(7)
                        val d = hex.removePrefix("#")
                        if (d.matches(Regex("[0-9a-fA-F]{6}"))) Look.pickSeed(0xFF000000.toInt() or d.toInt(16))
                    },
                    label = { Text("Свой цвет, #RRGGBB") },
                    isError = hex.isNotEmpty() && !valid,
                    singleLine = true
                )
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Показывать «Мои серверы»", Modifier.weight(1f))
                    Switch(Look.mine == 1, { Look.showMine(it) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("❄ Падающий снег", Modifier.weight(1f))
                    Switch(Look.snow == 1, { Look.setSnow(it) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Спрашивать перед отключением", Modifier.weight(1f))
                    Switch(Look.confirmOff == 1, { Look.setConfirm(it) })
                }
                Text("Стиль", fontWeight = FontWeight.Bold)
                styleNames.forEachIndexed { i, name ->
                    Pill(Look.style == i, name) { Look.pickStyle(i) }
                }
                Text("Тема (для стилей «Классика» и «Пиксельный»)", fontWeight = FontWeight.Bold)
                palettes.forEachIndexed { i, p ->
                    Row(
                        Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(p.bg)
                            .border(if (Look.theme == i) 3.dp else 1.dp, p.accent, RoundedCornerShape(14.dp))
                            .clickable { Look.select(i) }.padding(12.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Box(Modifier.size(24.dp).clip(CircleShape).background(p.accent))
                        Spacer(Modifier.width(12.dp))
                        Text(p.name, color = p.text)
                    }
                }
            }
        }
    )
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SubCloud(
    groupId: String,
    fallbackName: String,
    loading: Boolean,
    onUpdate: () -> Unit,
    onPing: () -> Unit,
    onSettings: () -> Unit,
    onRouting: () -> Unit,
    onDelete: () -> Unit,
    mine: Boolean,
    content: @Composable () -> Unit
) {
    val sub = remember(groupId, loading) { MmkvManager.decodeSubscription(groupId) }
    val info = sub?.usageInfo
    val open = Look.isOpen(groupId)
    val context = androidx.compose.ui.platform.LocalContext.current
    fun openLink(url: String) {
        runCatching { context.startActivity(android.content.Intent(android.content.Intent.ACTION_VIEW, android.net.Uri.parse(url))) }
    }
    var menu by remember { mutableStateOf(false) }
    var confirm by remember { mutableStateOf(false) }
    if (menu) ModalBottomSheet(onDismissRequest = { menu = false }) {
        val items = buildList<Pair<String, () -> Unit>> {
            if (!mine) add("✎  Редактировать" to onSettings)
            add("⑂  Маршрутизация" to onRouting)
            add("⟳  Обновить подписку" to onUpdate)
            add("⚡  Пинг" to onPing)
            add((if (Look.pinned == groupId) "📌  Открепить" else "📌  Закрепить") to { Look.pin(groupId) })
            if (!mine) add("🗑  Удалить" to { confirm = true })
        }
        items.forEach { (label, run) ->
            Text(label, Modifier.fillMaxWidth().clickable { menu = false; run() }.padding(horizontal = 24.dp, vertical = 16.dp), fontSize = 18.sp, fontWeight = FontWeight.Bold)
        }
        Spacer(Modifier.height(24.dp))
    }
    if (confirm) AlertDialog(
        onDismissRequest = { confirm = false },
        title = { Text("Удалить подписку?") },
        text = { Text("Подписка и все её серверы будут удалены.") },
        confirmButton = { TextButton(onClick = { confirm = false; onDelete() }) { Text("Удалить") } },
        dismissButton = { TextButton(onClick = { confirm = false }) { Text("Отмена") } }
    )
    Column(
        Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp).clip(cardShape())
            .background(MaterialTheme.colorScheme.surfaceContainer)
            .border(if (Look.style >= 2) 3.dp else 0.dp, if (Look.style >= 2) MaterialTheme.colorScheme.primary else Color.Transparent, cardShape())
    ) {
        Row(
            Modifier.fillMaxWidth()
                .background(if (Look.style == 3) MaterialTheme.colorScheme.primaryContainer else Color.Transparent)
                .clickable { Look.setOpen(listOf(groupId), !open) }
                .padding(start = 16.dp, end = 2.dp, top = 10.dp, bottom = 10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            val angle by animateFloatAsState(if (open) 90f else 0f, label = "chevron")
            Text("›", Modifier.graphicsLayer { rotationZ = angle }, fontSize = 28.sp)
            Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally) {
                Text(info?.title ?: fallbackName, fontWeight = FontWeight.Bold, fontSize = 20.sp, maxLines = 1)
                val updated = sub?.lastUpdated ?: 0L
                if (updated > 0) Text(
                    SimpleDateFormat("dd.MM.yyyy HH:mm", Locale.getDefault()).format(Date(updated)),
                    fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            val spin by rememberInfiniteTransition(label = "spin").animateFloat(
                0f, 360f, infiniteRepeatable(tween(900, easing = LinearEasing)), label = "angle"
            )
            val ink = MaterialTheme.colorScheme.onSurface
            IconButton(onClick = onUpdate) {
                Text("⟳", Modifier.graphicsLayer { rotationZ = if (loading) spin else 0f }, fontSize = 28.sp)
            }
            IconButton(onClick = onPing) {
                Canvas(Modifier.size(24.dp)) {
                    val w = 2.dp.toPx()
                    drawArc(ink, 135f, 270f, false, style = Stroke(w, cap = StrokeCap.Round))
                    drawLine(ink, center, Offset(size.width * 0.72f, size.height * 0.28f), w, StrokeCap.Round)
                }
            }
            IconButton(onClick = { menu = true }) { Text("•••", fontSize = 16.sp) }
        }
        if (info != null && open) {
            Row(Modifier.fillMaxWidth().padding(horizontal = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                val web = info.webPageUrl
                IconButton(onClick = { if (web != null) openLink(web) }, enabled = web != null) { Text("ⓘ", fontSize = 24.sp) }
                val total = if (info.total > 0) info.total.toTrafficString() else "∞"
                Text(
                    "${info.used.toTrafficString()}/$total",
                    Modifier.weight(1f).border(1.dp, MaterialTheme.colorScheme.outline, RoundedCornerShape(10.dp)).padding(vertical = 4.dp),
                    fontSize = 13.sp, textAlign = TextAlign.Center
                )
                if (info.expire > 0) Text(
                    "Истекает: " + SimpleDateFormat("dd.MM.yyyy", Locale.getDefault()).format(Date(info.expire * 1000)),
                    Modifier.padding(start = 10.dp), fontSize = 13.sp
                )
                val support = info.supportUrl
                IconButton(onClick = { if (support != null) openLink(support) }, enabled = support != null) { Text("➤", fontSize = 20.sp) }
            }
            val left = if (info.expire > 0) ((info.expire * 1000 - System.currentTimeMillis()) / 86_400_000L).coerceAtLeast(0) else -1L
            val note = listOfNotNull(if (left >= 0) "Осталось: $left дн" else null, info.announce).joinToString("\n")
            if (note.isNotEmpty()) Text(
                note, Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
                fontSize = 13.sp, textAlign = TextAlign.Center
            )
        }
        AnimatedVisibility(open) { Column { content() } }
    }
}

private fun describe(raw: String?): String? = runCatching {
    val list = org.json.JSONObject(raw!!).getJSONArray("outbounds")
    val out = (0 until list.length()).map { list.getJSONObject(it) }
        .first { it.optString("protocol") !in listOf("freedom", "blackhole", "dns") }
    val stream = out.optJSONObject("streamSettings")
    listOf(
        out.optString("protocol"),
        stream?.optString("network").orEmpty().ifEmpty { "tcp" },
        stream?.optString("security").orEmpty()
    ).filter { it.isNotEmpty() && it != "none" }.joinToString(" / ") { it.uppercase() } + " | JSON"
}.getOrNull()

private val flag = Regex("[\\x{1F1E6}-\\x{1F1FF}]{2}")

@Composable
fun ServerLine(guid: String, name: String, type: String, delayMs: Long, selected: Boolean, onClick: () -> Unit, onMore: () -> Unit) {
    val c = MaterialTheme.colorScheme
    val back by animateColorAsState(if (selected) c.primaryContainer else c.surfaceContainer, spring(), label = "row")
    val bar by animateDpAsState(if (selected) 5.dp else 0.dp, spring(dampingRatio = 0.5f), label = "bar")
    val info = remember(guid) { describe(MmkvManager.decodeServerRaw(guid)) ?: type }
    val icon = flag.find(name)?.value
    val title = if (icon != null) name.replaceFirst(icon, "").trim() else name
    HorizontalDivider(color = c.onSurface.copy(alpha = 0.08f))
    Row(
        Modifier.fillMaxWidth().height(IntrinsicSize.Min).background(back)
            .selectable(selected = selected, onClick = onClick),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Box(Modifier.width(bar.coerceAtLeast(0.dp)).fillMaxHeight().background(c.onSurface))
        Box(
            Modifier.padding(start = 14.dp, top = 12.dp, bottom = 12.dp).size(32.dp)
                .clip(RoundedCornerShape(7.dp)).background(c.onSurface.copy(alpha = 0.1f)),
            contentAlignment = Alignment.Center
        ) { Text(icon ?: "🌐", fontSize = 22.sp) }
        Column(Modifier.weight(1f).padding(start = 14.dp, top = 8.dp, bottom = 8.dp)) {
            Text(title, fontWeight = FontWeight.Bold, fontSize = 18.sp)
            Text(info, fontSize = 12.sp, color = c.onSurfaceVariant)
        }
        if (delayMs != 0L) Text(
            if (delayMs < 0) "н/д" else "${delayMs}мс",
            fontSize = 14.sp, color = c.onSurfaceVariant
        )
        IconButton(onClick = onMore) { Text("›", fontSize = 28.sp, color = c.onSurfaceVariant) }
    }
}

@Composable
fun HideAll(ids: List<String>) {
    val any = ids.any { Look.isOpen(it) }
    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp), horizontalArrangement = Arrangement.End) {
        TextButton(onClick = { Look.setOpen(ids, !any) }) { Text(if (any) "Скрыть все" else "Показать все") }
    }
}
''')

def between(path, start, end, new):
    p = base / path
    s = p.read_text()
    a = s.index(start)
    b = s.index(end, a)
    p.write_text(s[:a] + new + s[b:])

theme = "compose/Theme.kt"
between(theme, "    val dynamicColor by", "    val view = LocalView.current", """    val (baseScheme, darkTheme) = styledScheme()
    val scheme = baseScheme.smooth()
""")
sub(theme, "colorScheme = colorScheme\n", "colorScheme = scheme,\n            typography = styledTypography()\n")

main = "main/component/MainScreen.kt"
between(main, "                MainBottomBar(\n", "            }\n        }\n    }\n}", "")
between(main, "            Box(Modifier.fillMaxSize()) {\n", "        }\n    }\n}", """            val context = androidx.compose.ui.platform.LocalContext.current
            val states = groups.map { g ->
                key(g.id) { g to mainViewModel.serverGroupState(g.id).collectAsStateWithLifecycle().value }
            }
            LazyColumn(
                modifier = Modifier.fillMaxSize().padding(
                    start = innerPadding.calculateStartPadding(layoutDirection),
                    top = innerPadding.calculateTopPadding(),
                    end = innerPadding.calculateEndPadding(layoutDirection)
                ),
                contentPadding = PaddingValues(bottom = innerPadding.calculateBottomPadding() + 12.dp)
            ) {
                item {
                    Hero(
                        running = isRunning,
                        server = selectedGuid?.let { MmkvManager.decodeServerConfig(it)?.remarks } ?: "Сервер не выбран",
                        status = displayText,
                        onToggle = { onAction(MainAction.ToggleService) },
                        onCheck = { onAction(MainAction.TestCurrentServer) }
                    )
                }
                item { com.v2ray.ang.ui.mobile.compose.HideAll(states.map { it.first.id }) }
                states.sortedByDescending { it.first.id == Look.pinned }.forEach { (group, state) ->
                    val mine = MmkvManager.decodeSubscription(group.id)?.url.isNullOrBlank()
                    if (mine && (Look.mine == 0 || state.rows.isEmpty())) return@forEach
                    item(key = "cloud-" + group.id) {
                        SubCloud(
                            groupId = group.id,
                            fallbackName = if (mine) "Мои серверы" else if (group.remarks == "import sub") "Подписка" else group.remarks,
                            loading = isLoading,
                            mine = mine,
                            onSettings = {
                                context.startActivity(
                                    android.content.Intent(context, com.v2ray.ang.ui.mobile.SubEditActivity::class.java)
                                        .putExtra("subId", group.id)
                                )
                            },
                            onRouting = { onNavigate(MainDestination.Routing) },
                            onDelete = {
                                MmkvManager.removeSubscription(group.id)
                                onAction(MainAction.RefreshGroups)
                                mainViewModel.refreshSelectedGuid()
                            },
                            onUpdate = { mainViewModel.updateSubscriptionsOnly(group.id) },
                            onPing = {
                                onAction(MainAction.SelectGroup(group.id))
                                onAction(MainAction.TestRealAllServers)
                            }
                        ) {
                            state.rows.forEach { row ->
                                ServerLine(
                                    guid = row.guid,
                                    name = row.remarks,
                                    type = row.typeDescription,
                                    delayMs = row.testDelayMillis,
                                    selected = row.guid == selectedGuid,
                                    onClick = {
                                        onAction(MainAction.SelectGroup(group.id))
                                        onAction(MainAction.SelectServer(row.guid))
                                    },
                                    onMore = { shareTarget = Triple(row.guid, row.profile, true) }
                                )
                            }
                        }
                    }
                }
            }
            if (Look.snow == 1) com.v2ray.ang.ui.mobile.compose.Snow()
""")
sub(main, "import com.v2ray.ang.ui.mobile.compose.LocalDarkTheme\n", """import com.v2ray.ang.ui.mobile.compose.LocalDarkTheme
import com.v2ray.ang.ui.mobile.compose.Hero
import com.v2ray.ang.ui.mobile.compose.SubCloud
import com.v2ray.ang.ui.mobile.compose.ServerLine
import com.v2ray.ang.ui.mobile.compose.Look
import com.v2ray.ang.handler.MmkvManager
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.runtime.key
""")

drawer = "main/component/MainDrawer.kt"
sub(drawer, "            drawerItems.forEachIndexed", "            com.v2ray.ang.ui.mobile.compose.ThemeItem()\n            drawerItems.forEachIndexed")

top = "main/component/MainTopBar.kt"
sub(top, "title = stringResource(R.string.title_server),", 'title = "",')
sub(top, "    onMenuClick: () -> Unit,\n", "    onMenuClick: () -> Unit,\n    onNavigate: (MainDestination) -> Unit,\n")
sub(top, "                    MoreMenuContent { action ->\n", """                    listOf<Pair<String, () -> Unit>>(
                        "Настройки" to { onNavigate(MainDestination.Settings) },
                        "Маршрутизация" to { onNavigate(MainDestination.Routing) },
                        "Обновить подписку" to { onAction(MainAction.UpdateSubscriptions) },
                        "Пинг" to { onAction(MainAction.TestRealAllServers) }
                    ).forEach { (label, run) ->
                        androidx.compose.material3.DropdownMenuItem(
                            text = { androidx.compose.material3.Text(label) },
                            onClick = { showMenu = false; run() }
                        )
                    }
                    com.v2ray.ang.ui.mobile.compose.SubscriptionMenuItems(
                        onClose = { showMenu = false },
                        onDeleted = { onAction(MainAction.RefreshGroups) }
                    )
                    androidx.compose.material3.HorizontalDivider()
                    MoreMenuContent { action ->
""")
sub(main, "onMenuClick = { scope.launch { drawerState.open() } },\n", "onMenuClick = { scope.launch { drawerState.open() } },\n                    onNavigate = onNavigate,\n")

data = base.parents[1]
def edit(rel, old, new):
    p = data / rel
    s = p.read_text()
    assert s.count(old) == 1, f"{rel}: не найдено {old!r}"
    p.write_text(s.replace(old, new))
edit("dto/entities/SubscriptionUsageInfo.kt", "    val webPageUrl: String? = null,\n", "    val webPageUrl: String? = null,\n    val announce: String? = null,\n")
edit("handler/AngConfigManager.kt", """                    webPageUrl = headers["Profile-Web-Page-Url"],
                )
""", """                    webPageUrl = headers["Profile-Web-Page-Url"],
                )?.copy(announce = headers["announce"]?.let { value ->
                    runCatching {
                        if (value.startsWith("base64:")) com.v2ray.ang.util.Base64Util.decode(value.substring(7)) else value
                    }.getOrNull()?.trim()?.take(600)
                })
""")

# Старый формат VLESS (settings.vnext) -> новый, плоский
cm = base.parents[1] / "core/CoreConfigManager.kt"
s = cm.read_text()
mark = "        // Inject or remove traffic statistics configuration based on user preference\n"
assert s.count(mark) == 1, "CoreConfigManager.kt: место для вставки не найдено"
fix = '''        json.get("outbounds")?.takeIf { it.isJsonArray }?.asJsonArray?.forEach { item ->
            val outbound = item.takeIf { it.isJsonObject }?.asJsonObject ?: return@forEach
            if (outbound.get("protocol")?.asString != "vless") return@forEach
            val settings = outbound.get("settings")?.takeIf { it.isJsonObject }?.asJsonObject ?: return@forEach
            val server = settings.get("vnext")?.takeIf { it.isJsonArray }?.asJsonArray
                ?.firstOrNull()?.asJsonObject ?: return@forEach
            val flat = JsonObject()
            server.get("users")?.asJsonArray?.firstOrNull()?.asJsonObject?.entrySet()
                ?.forEach { flat.add(it.key, it.value) }
            flat.add("address", server.get("address"))
            flat.add("port", server.get("port"))
            outbound.add("settings", flat)
        }

'''
cm.write_text(s.replace(mark, fix + mark))

print("OK")

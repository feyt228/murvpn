import pathlib, re
base = pathlib.Path("V2rayNG/app/src/main/java/com/v2ray/ang/ui/mobile")

def sub(path, old, new):
    p = base / path
    s = p.read_text()
    assert s.count(old) == 1, f"{path}: не найдено {old!r}"
    p.write_text(s.replace(old, new))

(base / "compose/Custom.kt").write_text(r'''package com.v2ray.ang.ui.mobile.compose

import androidx.compose.foundation.*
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
    fun scheme(): ColorScheme = (if (dark) darkColorScheme() else lightColorScheme()).copy(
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
    Palette("Мятная ночь", true, 0xFF0F2224, 0xFF183336, 0xFF6FD6BD, 0xFFE3F6F1, 0xFF22484A)
)

object Look {
    var theme by mutableIntStateOf(
        (MmkvManager.decodeSettingsString("look_theme", "0")?.toIntOrNull() ?: 0).coerceIn(0, palettes.lastIndex)
    )
    fun select(i: Int) {
        theme = i
        MmkvManager.encodeSettings("look_theme", i.toString())
    }
}

@Composable
fun Hero(running: Boolean, status: String, onToggle: () -> Unit, onCheck: () -> Unit) {
    var seconds by remember { mutableLongStateOf(0L) }
    LaunchedEffect(running) {
        if (!running) return@LaunchedEffect
        var start = MmkvManager.decodeSettingsString("look_start", "0")?.toLongOrNull() ?: 0L
        if (start == 0L) {
            start = System.currentTimeMillis()
            MmkvManager.encodeSettings("look_start", start.toString())
        }
        while (true) {
            seconds = (System.currentTimeMillis() - start) / 1000
            delay(1000)
        }
    }
    val c = MaterialTheme.colorScheme
    Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(
            Modifier.size(200.dp).clip(CircleShape)
                .background(c.primary.copy(alpha = if (running) 0.18f else 0.07f))
                .clickable {
                    MmkvManager.encodeSettings("look_start", "0")
                    onToggle()
                },
            contentAlignment = Alignment.Center
        ) {
            val inner = if (running) c.primary else c.surfaceContainer
            val ink = if (running) c.onPrimary else c.primary
            Column(
                Modifier.size(156.dp).clip(CircleShape).background(inner).border(3.dp, c.primary, CircleShape),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                Canvas(Modifier.size(40.dp)) {
                    val w = 4.dp.toPx()
                    drawArc(ink, -60f, 300f, false, Offset(w, w), Size(size.width - 2 * w, size.height - 2 * w), style = Stroke(w, cap = StrokeCap.Round))
                    drawLine(ink, Offset(size.width / 2, 0f), Offset(size.width / 2, size.height / 2), w, StrokeCap.Round)
                }
                Spacer(Modifier.height(8.dp))
                Text(if (running) "Подключено" else "Подключить", color = ink, fontWeight = FontWeight.Bold)
                if (running) Text("%02d:%02d:%02d".format(seconds / 3600, seconds / 60 % 60, seconds % 60), color = ink, fontSize = 18.sp)
            }
        }
        TextButton(onClick = onCheck) { Text(status, maxLines = 2) }
    }
}

@Composable
fun ThemeItem() {
    var themes by remember { mutableStateOf(false) }
    NavigationDrawerItem(
        label = { Text("Тема") },
        icon = { Text("🎨") },
        selected = false,
        onClick = { themes = true },
        modifier = Modifier.padding(NavigationDrawerItemDefaults.ItemPadding)
    )
    if (themes) AlertDialog(
        onDismissRequest = { themes = false },
        confirmButton = { TextButton(onClick = { themes = false }) { Text("Готово") } },
        title = { Text("Тема") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) {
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

@Composable
fun SubCloud(
    groupId: String,
    fallbackName: String,
    loading: Boolean,
    onUpdate: () -> Unit,
    onPing: () -> Unit,
    content: @Composable () -> Unit
) {
    val sub = remember(groupId, loading) { MmkvManager.decodeSubscription(groupId) }
    val info = sub?.usageInfo
    val key = "look_closed_$groupId"
    var open by remember(groupId) { mutableStateOf(MmkvManager.decodeSettingsString(key, "0") != "1") }
    Column(
        Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp).clip(RoundedCornerShape(26.dp))
            .background(MaterialTheme.colorScheme.surfaceContainer)
    ) {
        Row(
            Modifier.fillMaxWidth().clickable {
                open = !open
                MmkvManager.encodeSettings(key, if (open) "0" else "1")
            }.padding(start = 16.dp, end = 4.dp, top = 10.dp, bottom = 10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(if (open) "▾" else "▸", fontSize = 20.sp)
            Spacer(Modifier.width(10.dp))
            Column(Modifier.weight(1f)) {
                Text(info?.title ?: fallbackName, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                if (info != null) {
                    val total = if (info.total > 0) info.total.toTrafficString() else "∞"
                    val until = if (info.expire > 0) ", до " + SimpleDateFormat("dd.MM.yyyy", Locale.getDefault()).format(Date(info.expire * 1000)) else ""
                    Text("${info.used.toTrafficString()} / $total$until", fontSize = 12.sp)
                }
            }
            IconButton(onClick = onUpdate) { Text("⟳", fontSize = 24.sp, color = MaterialTheme.colorScheme.primary) }
            IconButton(onClick = onPing) { Text("⚡", fontSize = 18.sp) }
        }
        if (open) content()
    }
}

@Composable
fun ServerLine(name: String, type: String, delayMs: Long, selected: Boolean, onClick: () -> Unit, onMore: () -> Unit) {
    Row(
        Modifier.fillMaxWidth()
            .background(if (selected) MaterialTheme.colorScheme.primaryContainer else Color.Transparent)
            .clickable(onClick = onClick)
            .padding(start = 16.dp, end = 4.dp, top = 6.dp, bottom = 6.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column(Modifier.weight(1f)) {
            Text(name, fontWeight = if (selected) FontWeight.Bold else FontWeight.Normal)
            Text(type, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        if (delayMs != 0L) Text(
            if (delayMs < 0) "нет ответа" else "$delayMs мс",
            fontSize = 12.sp, color = MaterialTheme.colorScheme.primary
        )
        IconButton(onClick = onMore) { Text("⋮", fontSize = 22.sp) }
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
between(theme, "    val dynamicColor by", "    val view = LocalView.current", """    val palette = palettes[Look.theme]
    val darkTheme = palette.dark
    val scheme = palette.scheme()
""")
sub(theme, "colorScheme = colorScheme\n", "colorScheme = scheme\n")

main = "main/component/MainScreen.kt"
between(main, "                MainBottomBar(\n", "            }\n        }\n    }\n}", "")
between(main, "            Box(Modifier.fillMaxSize()) {\n", "            }\n        }\n    }\n}", """            val states = groups.map { g ->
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
                        status = displayText,
                        onToggle = { onAction(MainAction.ToggleService) },
                        onCheck = { onAction(MainAction.TestCurrentServer) }
                    )
                }
                states.forEach { (group, state) ->
                    if (state.rows.isEmpty() && MmkvManager.decodeSubscription(group.id) == null) return@forEach
                    item(key = "cloud-" + group.id) {
                        SubCloud(
                            groupId = group.id,
                            fallbackName = if (group.remarks == "Default" || group.remarks == "import sub") "Мои серверы" else group.remarks,
                            loading = isLoading,
                            onUpdate = { mainViewModel.updateSubscriptionsOnly(group.id) },
                            onPing = {
                                onAction(MainAction.SelectGroup(group.id))
                                onAction(MainAction.TestRealAllServers)
                            }
                        ) {
                            state.rows.forEach { row ->
                                ServerLine(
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
""")
sub(main, "import com.v2ray.ang.ui.mobile.compose.LocalDarkTheme\n", """import com.v2ray.ang.ui.mobile.compose.LocalDarkTheme
import com.v2ray.ang.ui.mobile.compose.Hero
import com.v2ray.ang.ui.mobile.compose.SubCloud
import com.v2ray.ang.ui.mobile.compose.ServerLine
import com.v2ray.ang.handler.MmkvManager
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.runtime.key
""")

drawer = "main/component/MainDrawer.kt"
sub(drawer, "            drawerItems.forEachIndexed", "            com.v2ray.ang.ui.mobile.compose.ThemeItem()\n            drawerItems.forEachIndexed")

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

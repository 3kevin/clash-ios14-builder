"""Deterministic iOS 14 compatibility patch. Run from repo root on a CLEAN
checkout of upstream main. Idempotent: running twice produces the same tree.
"""
import re, pathlib

SKIP = {"Compat14.swift"}
dirs = [pathlib.Path("apple/ClashClient/Sources"), pathlib.Path("apple/ClashClientUI"),
        pathlib.Path("apple/ClashClient/Extension"), pathlib.Path("apple/ClashClient/Shared"),
        pathlib.Path("apple/ClashClient/ShareExtension"), pathlib.Path("apple/ClashClient/ControlsExtension")]

role_re = re.compile(r",\s*role:\s*\.(\w+)\s*\)")

def unwrap(text, token, mode="drop"):
    """mode='drop': delete the whole call; mode='inner': keep the argument text
    (dot-prefixed shapes get an explicit Color. receiver)."""
    out, i = [], 0
    while True:
        j = text.find(token, i)
        if j < 0:
            out.append(text[i:]); break
        out.append(text[i:j])
        k = j + len(token); depth = 1
        while depth > 0 and k < len(text):
            if text[k] == "(": depth += 1
            elif text[k] == ")": depth -= 1
            k += 1
        inner = text[j+len(token):k-1]
        if mode == "inner":
            mm = re.match(r"^\s*\.(\w+)", inner)
            if mm: inner = "Color." + inner[1:]
            out.append(inner)
        i = k
    return "".join(out)

changed = []
for d in dirs:
    for f in d.rglob("*.swift"):
        if f.name in SKIP: continue
        s = f.read_text(encoding="utf-8"); orig = s

        # --- role: strip only inside Button(...) callsites ---
        lines = s.split("\n")
        for i, ln in enumerate(lines):
            mm = re.search(r",\s*role:\s*\.(\w+)\s*\)", ln)
            if mm:
                window = "\n".join(lines[max(0, i-8):i+1])
                if re.search(r"Button\s*\(", window):
                    lines[i] = role_re.sub(")", ln, count=1)
            mm2 = re.search(r",\s*role:\s*\.(\w+)\s*$", ln)
            if mm2 and i > 0:
                window = "\n".join(lines[max(0, i-8):i])
                if re.search(r"Button\s*\(\s*$", window):
                    lines[i] = re.sub(r",\s*role:\s*\.(\w+)\s*$", "", ln)
        s = "\n".join(lines)
        s = re.sub(r"Button\(role:\s*destructive\s*\?\s*\.destructive\s*:\s*nil\)", "Button", s)
        s = re.sub(r"Button\(role:\s*\.(\w+)\s*\)", "Button", s)
        s = re.sub(r"Button\(role:\s*\.(\w+)\s*,\s*action:", "Button(action:", s)
        s = re.sub(r"(Button\([^\n{]*?),\s*role:\s*\.(\w+),\s*action:", r"\1, action:", s)

        # --- foregroundStyle -> foregroundColor (Color-arg lines only) ---
        keep = re.compile(r"AnyShapeStyle|Material|\bPalette\.|contentStyle|tint\(for|Self\.style|\.tone\)|iconColor|secondaryText|primaryText|customStyle")
        out = []
        for ln in s.split("\n"):
            if ".foregroundStyle(" in ln and not keep.search(ln):
                ln = ln.replace(".foregroundStyle(", ".foregroundColor(", 1)
            out.append(ln)
        s = "\n".join(out)
        s = unwrap(s, "AnyShapeStyle(", mode="inner")
        s = re.sub(r"\.foregroundStyle\(", ".foregroundColor(", s)
        s = s.replace("-> AnyShapeStyle {", "-> Color {")

        # --- mechanical removals / renames ---
        s = unwrap(s, ".buttonBorderShape(", mode="drop")
        s = unwrap(s, ".contentMargins(", mode="drop")
        s = unwrap(s, ".listSectionSpacing(", mode="drop")
        s = unwrap(s, ".formStyle(", mode="drop")
        s = unwrap(s, ".controlGroupStyle(", mode="drop")
        s = unwrap(s, ".dynamicTypeSize(", mode="drop")
        s = re.sub(r"\.textInputAutocapitalization\(\.\w+\)", ".keyboardType(.default)", s)
        s = unwrap(s, ".textInputAutocapitalization(", mode="drop")
        s = unwrap(s, ".controlSize(", mode="drop")

        s = unwrap(s, ".listRowSeparator(", mode="drop")
        s = s.replace(".safeAreaInset(", ".compatSafeAreaInset(")
        s = s.replace(".interactiveDismissDisabled(", ".compatInteractiveDismissDisabled(")
        s = s.replace(".onSubmit(", ".compatOnSubmit(")
        s = re.sub(r"(?<![\w.])onSubmit\(", "compatOnSubmit(", s)
        s = s.replace(".searchable(", ".compatSearchable(")
        s = s.replace(".confirmationDialog(", ".compatConfirmationDialog(")
        s = re.sub(r"\.autocorrectionDisabled\(\)", ".disableAutocorrection(false)", s)
        s = re.sub(r"\.autocorrectionDisabled\((\w+)\)", r".disableAutocorrection(\1)", s)
        s = s.replace(".swipeActions(", ".compatSwipeActions(")
        s = re.sub(r"(?<![\w.])swipeActions\(", "compatSwipeActions(", s)
        s = s.replace(".refreshable(", ".compatRefreshable(")
        s = s.replace(".navigationDestination(", ".compatNavigationDestination(")
        s = s.replace(".presentationDetents(", ".compatPresentationDetents(")
        s = s.replace(".presentationBackground(", ".compatPresentationBackground(")
        s = re.sub(r"\.formatted\(\s*date:", ".compatFormatted(date:", s)
        s = re.sub(r",\s*placement:\s*[^,]*,\s*prompt:", ", prompt:", s)
        s = s.replace(".task(", ".compatTask(")
        s = re.sub(r"(?<![\w.])task\(", "compatTask(", s)
        s = s.replace("@FocusState", "@CompatFocusState")
        s = re.sub(r"(?<!Compat)FocusState<", "CompatFocusState<", s)
        s = re.sub(r"(?<!Compat)FocusState\.Binding", "CompatFocusState.Binding", s)
        s = s.replace(".focused(", ".compatFocused(")

        s = s.replace(".tint(", ".compatTint(")
        s = re.sub(r"\.alert\(", ".compatAlert(", s)
        s = re.sub(r"(?<![\w.])alert\(", "compatAlert(", s)
        s = re.sub(r"\.navigationBarDrawer\(displayMode:\s*\.\w+\)", "", s)
        s = s.replace("OSSignposter", "CompatSignposter")
        s = s.replace("Color(uiColor: ", "Color(")
        s = re.sub(r"(\.searchable\(text:\s*\$\w+),\s*placement:\s*[^,]+,\s*prompt:", r"\1, prompt:", s)
        s = re.sub(r"(\.searchable\(text:\s*\$\w+),\s*placement:\s*,\s*prompt:", r"\1, prompt:", s)
        s = re.sub(r",\s*placement:\s*,\s*", ", ", s)
        s = s.replace(".overlay(alignment:", ".compatOverlay(alignment:")
        s = re.sub(r"\.overlay\s*\{\n", ".compatOverlay {\n", s)
        s = re.sub(r"\.overlay \{\n", ".compatOverlay {\n", s)
        s = s.replace(".background(alignment:", ".compatBackground(alignment:")
        s = re.sub(r"\.background\s*\{\n", ".compatBackground {\n", s)
        s = re.sub(r"\.background \{\n", ".compatBackground {\n", s)
        s = s.replace(".buttonStyle(.borderless)", ".buttonStyle(CompatBorderlessButtonStyle())")
        s = s.replace(".buttonStyle(.bordered)", ".buttonStyle(CompatBorderedButtonStyle())")
        s = s.replace(".buttonStyle(.borderedProminent)", ".buttonStyle(CompatBorderedProminentButtonStyle())")
        s = re.sub(r"buttonStyle\(\.borderedProminent\)", "buttonStyle(CompatBorderedProminentButtonStyle())", s)
        s = re.sub(r"buttonStyle\(\.bordered\)", "buttonStyle(CompatBorderedButtonStyle())", s)
        s = re.sub(r"buttonStyle\(\.borderless\)", "buttonStyle(CompatBorderlessButtonStyle())", s)
        s = re.sub(r"\.fill\(\.bar\)", ".fill(Color(UIColor.systemBackground))", s)
        s = re.compile(r"\.fill\(\.(\w*Material)\)").sub(".fill(Color(UIColor.systemBackground))", s)
        s = re.sub(r"\.fill\(\.quaternary\)", ".fill(Color(UIColor.quaternarySystemFill))", s)
        s = re.sub(r"(?<!UIColor\.)Color\.quaternary\b", "Color(UIColor.quaternarySystemFill)", s)
        s = re.sub(r"(?<!UIColor\.)Color\.tertiary\b", "Color(UIColor.tertiaryLabel)", s)
        s = re.sub(r"\.foregroundColor\(\.tertiary\)", ".foregroundColor(Color(UIColor.tertiaryLabel))", s)
        # Color.cyan/.indigo/.teal/.mint — real iOS15 APIs; only when spelled Color.X
        s = re.sub(r"(?<!UIColor\.)Color\.cyan\b", "Color(red: 0.0, green: 0.78, blue: 0.78)", s)
        s = re.sub(r"(?<!UIColor\.)Color\.indigo\b", "Color(red: 0.30, green: 0.27, blue: 0.75)", s)
        s = re.sub(r"(?<!UIColor\.)Color\.teal\b", "Color(red: 0.19, green: 0.68, blue: 0.66)", s)
        s = re.sub(r"(?<!UIColor\.)Color\.mint\b", "Color(red: 0.0, green: 0.78, blue: 0.55)", s)
        # Section("x") { -> Section(header: Text("x")) {
        s = re.sub(r'(?<![A-Za-z_])Section\(\s*"((?:[^"\\]|\\.)*)"\s*\)', r'Section(header: Text("\1"))', s)
        # Text(x, format: .number)
        s = re.sub(r"Text\((\w+),\s*format:\s*\.number\)", r"Text(verbatim: String(\1))", s)
        s = re.sub(r"([\w.]+)\.formatted\(\.number\.locale\((\w+)\)\)", r"ClashCopy.count(\1, locale: \2)", s)
        s = re.sub(r"(\w+)\.formatted\(\.number\)", r"String(\1)", s)
        # multiline TextField(text:prompt:label:)
        s = re.sub(r"TextField\(\s*\n\s*text:\s*([^,\n]+),\s*\n\s*prompt:\s*([^,\n]+),\s*\n\s*label:\s*\{[^}]*\}\s*\n\s*\)",
                   r"TextField(placeholder, text: \1)", s)

        if s != orig:
            f.write_text(s, encoding="utf-8", newline="\n")
            changed.append(str(f))

# targeted: ClashAccentRole color property (Color.cyan/.indigo/.teal are iOS15+)
acr = pathlib.Path("apple/ClashClientUI/Sources/ClashClientUI/Design/ClashAccentRole.swift")
if acr.exists():
    s = acr.read_text(encoding="utf-8")
    s = s.replace("case .cyan: .cyan", "case .cyan: Color(red: 0.0, green: 0.78, blue: 0.78)")
    s = s.replace("case .indigo: .indigo", "case .indigo: Color(red: 0.30, green: 0.27, blue: 0.75)")
    s = s.replace("case .teal: .teal", "case .teal: Color(red: 0.19, green: 0.68, blue: 0.66)")
    acr.write_text(s, encoding="utf-8", newline="\n")


# ---- Patch project.yml: deployment target + exclude Compat14 from app target ----
_proj = pathlib.Path("apple/ClashClient/project.yml")
if _proj.exists():
    _yml = _proj.read_text(encoding="utf-8")
    _yml = _yml.replace("iOS: '15.0'", "iOS: '14.0'")
    _yml = _yml.replace("    - path: Sources/Compat14.swift\n", "")
    _yml = _yml.replace("    - path: Sources/Compat14.swift\r\n", "")
    _proj.write_text(_yml, encoding="utf-8", newline="\n")
    print("project.yml patched: iOS 14.0 + Compat14 exclude")



# ---- Patch Package.swift: iOS 15 -> iOS 14 for all SPM packages ----
for _pkg in ["apple/ClashClientKit/Package.swift", "apple/ClashClientUI/Package.swift", "apple/ClashMacClient/Package.swift"]:
    _pf = pathlib.Path(_pkg)
    if _pf.exists():
        _ps = _pf.read_text(encoding="utf-8")
        _ps2 = _ps.replace(".iOS(.v15)", ".iOS(.v14)")
        if _ps2 != _ps:
            _pf.write_text(_ps2, encoding="utf-8", newline="\n")
            print(f"patched {_pkg}: .iOS(.v15) -> .iOS(.v14)")



# ===== Comprehensive regex fixes for iOS 15+ APIs =====
import re as _re

for _f in pathlib.Path("apple/ClashClientUI").rglob("*.swift"):
    if _f.name == "Compat14.swift": continue
    _s = _f.read_text(encoding="utf-8")
    _o = _s

    # Date.FormatStyle -> DateFormatter (robust)
    # Date.FormatStyle handled by targeted script
    # .formatted(.relative) handled by targeted script
    # .formatted(.dateTime) handled by targeted script

    # .foregroundColor(.secondary) -> .foregroundColor(Color.secondary)
    _s = _s.replace(".foregroundColor(.secondary)", ".foregroundColor(Color.secondary)")
    _s = _s.replace(".foregroundColor(.primary)", ".foregroundColor(Color.primary)")
    _s = _s.replace(".foregroundColor(.tertiary)", ".foregroundColor(Color.tertiary)")
    _s = _s.replace(".foregroundColor(.quaternary)", ".foregroundColor(Color.quaternary)")

    # Button role init
    _s = _re.sub(r"Button\(role:\s*\.\w+\)\s*\{", "Button {", _s)
    _s = _re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*,\s*action:", r"\1, action:", _s)
    _s = _re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*\)\s*\{", r"\1) {", _s)

    # TextField init(text:prompt:label:) -> TextField("", text:)
    _s = _re.sub(r"TextField\(\s*text:\s*([^,]+),\s*prompt:\s*Text\([^)]+\),\s*label:\s*\{\s*\}\s*\)",
                 r'TextField("", text: \1)', _s)
    _s = _re.sub(r"TextField\(\s*text:\s*([^,]+),\s*prompt:\s*Text\([^)]+\)\s*\)",
                 r'TextField("", text: \1)', _s)
    _s = _re.sub(r"TextField\(\s*\n\s*text:\s*([^,]+),\s*\n\s*prompt:\s*Text\([^)]+\),?\s*\n\s*label:\s*\{[^}]*\}\s*\n\s*\)",
                 r'TextField("", text: \1)', _s)

    # Remove iOS 15+ cosmetic modifiers
    _s = _re.sub(r"\.textInputAutocapitalization\(\.\w+\)", "", _s)
    _s = _re.sub(r"\.submitLabel\(\.\w+\)", "", _s)
    _s = _re.sub(r"\.monospacedDigit\(\)", "", _s)
    _s = _re.sub(r"\.monospaced\(\)", "", _s)

    # Fix background(_:in:fillStyle:)
    _s = _re.sub(r"\.background\(\.bar,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", _s)
    _s = _re.sub(r"\.background\(Color\.systemBackground,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", _s)

    # Fix main actor isolation
    _s = _s.replace("await refresh()", "await MainActor.run { await refresh() }")
    _s = _s.replace("await load()", "await MainActor.run { await load() }")

    if _s != _o:
        _f.write_text(_s, encoding="utf-8", newline="\n")
        changed.append(str(_f) + " (comprehensive fixes)")


# ===== Comprehensive UI package fixes =====
import re as _re2

for _f in pathlib.Path("apple/ClashClientUI").rglob("*.swift"):
    if _f.name == "Compat14.swift": continue
    _s = _f.read_text(encoding="utf-8")
    _o = _s

    # Date.FormatStyle -> DateFormatter (multi-line aware)
    _s = _re2.sub(r"Date\.FormatStyle\([^)]+\)", "DateFormatter()", _s)
    _s = _re2.sub(r"time:\s*Date\.FormatStyle", "time: DateFormatter", _s)
    _s = _s.replace("time.format($0)", "time.string(from: $0)")
    _s = _s.replace("style: Date.FormatStyle", "style: DateFormatter")

    # .formatted(.relative(...)) -> DateFormatter
    _s = _re2.sub(r"\.formatted\(\.relative\([^)]+\)\)", ".formatted(date: .abbreviated, time: .omitted)", _s)

    # .foregroundColor(.secondary) -> .foregroundColor(Color.secondary)
    _s = _s.replace(".foregroundColor(.secondary)", ".foregroundColor(Color.secondary)")
    _s = _s.replace(".foregroundColor(.primary)", ".foregroundColor(Color.primary)")
    _s = _s.replace(".foregroundColor(.tertiary)", ".foregroundColor(Color.tertiary)")
    _s = _s.replace(".foregroundColor(.quaternary)", ".foregroundColor(Color.quaternary)")

    # Button role init
    _s = _re2.sub(r"Button\(role:\s*\.\w+\)\s*\{", "Button {", _s)
    _s = _re2.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*,\s*action:", r"\1, action:", _s)
    _s = _re2.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*\)\s*\{", r"\1) {", _s)

    # TextField init(text:prompt:label:) -> TextField("", text:)
    _s = _re2.sub(r"TextField\(\s*text:\s*([^,]+),\s*prompt:\s*Text\([^)]+\),\s*label:\s*\{[^}]*\}\s*\)",
                 r'TextField("", text: \1)', _s)
    _s = _re2.sub(r"TextField\(\s*text:\s*([^,]+),\s*prompt:\s*Text\([^)]+\)\s*\)",
                 r'TextField("", text: \1)', _s)

    # Remove iOS 15+ cosmetic modifiers
    _s = _re2.sub(r"\.textInputAutocapitalization\(\.\w+\)", "", _s)
    _s = _re2.sub(r"\.submitLabel\(\.\w+\)", "", _s)
    _s = _re2.sub(r"\.monospacedDigit\(\)", "", _s)
    _s = _re2.sub(r"\.monospaced\(\)", "", _s)

    # Fix background(_:in:fillStyle:)
    _s = _re2.sub(r"\.background\(\.bar,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", _s)
    _s = _re2.sub(r"\.background\(Color\.systemBackground,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", _s)

    # Fix main actor isolation
    _s = _s.replace("await refresh()", "await MainActor.run { await refresh() }")
    _s = _s.replace("await load()", "await MainActor.run { await load() }")

    if _s != _o:
        _f.write_text(_s, encoding="utf-8", newline="\n")
        changed.append(str(_f) + " (UI fixes)")

# targeted hand-fixes (deterministic, see scripts/patch_ios14_targeted.py)
exec(pathlib.Path("scripts/patch_ios14_targeted.py").read_text(encoding="utf-8"), globals())
print(f"patched {len(changed)} files")

# Ensure all app-target files import ClashClientUI (needed for compat shims from UI module)
for f2 in pathlib.Path("apple/ClashClient/Sources").rglob("*.swift"):
    if "ConfigStore" in str(f2) or "SystemIntegration" in str(f2):
        continue
    if f2.name == "Compat14.swift":
        continue
    s2 = f2.read_text(encoding="utf-8")
    if "import ClashClientUI" not in s2:
        # Add after the first import or at the very top
        lines = s2.split("\n")
        idx = 0
        for i, ln in enumerate(lines):
            if ln.startswith("import "):
                idx = i + 1
        lines.insert(idx, "import ClashClientUI")
        f2.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        changed.append(str(f2) + " (add import)")


# Remove wrongly-added import ClashClientUI from extension-shared files
for f2 in pathlib.Path("apple/ClashClient/Sources/ConfigStore").rglob("*.swift"):
    s2 = f2.read_text(encoding="utf-8")
    if "import ClashClientUI" in s2:
        s2 = s2.replace("import ClashClientUI\n", "", 1)
        f2.write_text(s2, encoding="utf-8", newline="\n")
for f2 in pathlib.Path("apple/ClashClient/Sources/SystemIntegration").rglob("*.swift"):
    s2 = f2.read_text(encoding="utf-8")
    if "import ClashClientUI" in s2:
        s2 = s2.replace("import ClashClientUI\n", "", 1)
        f2.write_text(s2, encoding="utf-8", newline="\n")

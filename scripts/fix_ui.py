import pathlib, re
changed = []
for f in pathlib.Path("apple/ClashClientUI").rglob("*.swift"):
    if f.name == "Compat14.swift": continue
    s = f.read_text(encoding="utf-8")
    o = s
    s = re.sub(r"Date[.]FormatStyle[(][^)]*[)]", "DateFormatter()", s)
    s = re.sub(r"time:[ ]*Date[.]FormatStyle", "time: DateFormatter", s)
    s = s.replace("time.format($0)", "time.string(from: $0)")
    s = s.replace("style: Date.FormatStyle", "style: DateFormatter")
    s = re.sub(r"[.]formatted[(][.]relative[(][^)]*[)][)]", ".formatted()", s)
    s = s.replace(".foregroundColor(.secondary)", ".foregroundColor(Color.secondary)")
    s = s.replace(".foregroundColor(.primary)", ".foregroundColor(Color.primary)")
    s = s.replace(".foregroundColor(.tertiary)", ".foregroundColor(Color.tertiary)")
    s = s.replace(".foregroundColor(.quaternary)", ".foregroundColor(Color.quaternary)")
    s = re.sub(r"Button[(]role:[ ]*[.][w]+[)][ ]*[{]", "Button {", s)
    s = re.sub(r"(Button[(][^)]*?),[ ]*role:[ ]*[.][w]+[ ]*,[ ]*action:", r"\1, action:", s)
    s = re.sub(r"(Button[(][^)]*?),[ ]*role:[ ]*[.][w]+[ ]*[)][ ]*[{]", r"\1) {", s)
    s = re.sub(r"[.]textInputAutocapitalization[(][.][w]+[)]", "", s)
    s = re.sub(r"[.]submitLabel[(][.][w]+[)]", "", s)
    s = re.sub(r"[.]monospacedDigit[(][)]", "", s)
    s = re.sub(r"[.]monospaced[(][)]", "", s)
    s = re.sub(r"[.]background[(][.]bar,[ ]*in:[ ]*[w]+[)]", ".background(Color(UIColor.systemBackground))", s)
    s = re.sub(r"[.]background[(]Color[.]systemBackground,[ ]*in:[ ]*[w]+[)]", ".background(Color(UIColor.systemBackground))", s)
    s = s.replace("await refresh()", "await MainActor.run { await refresh() }")
    s = s.replace("await load()", "await MainActor.run { await load() }")
    if s != o:
        f.write_text(s, encoding="utf-8", newline="\n")
        changed.append(str(f))
print(f"post-patch: {len(changed)} files changed")

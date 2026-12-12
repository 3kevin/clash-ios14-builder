# Targeted deterministic fixes, executed by patch_ios14.py (globals shared).
import pathlib

def replace_in(rel, pairs):
    f = pathlib.Path(rel)
    if not f.exists():
        print("MISS", rel); return
    s = f.read_text(encoding="utf-8")
    o = s
    for a, b in pairs:
        s = s.replace(a, b)
    if s != o:
        f.write_text(s, encoding="utf-8", newline="\n")
        changed.append(rel + " (targeted)")
    else:
        print("NOOP", rel)

# implicit member .tint in foregroundColor (ShareExtension has no Color.tint shim access issues)
for d in dirs:
    for f in d.rglob("*.swift"):
        if f.name in SKIP:
            continue
        s = f.read_text(encoding="utf-8")
        o = s
        s = s.replace(".foregroundColor(.tint)", ".foregroundColor(Color.accentColor)")
        s = s.replace(
            ".foregroundColor(.white, isSelected ? Color.tint : Color.secondary.opacity(0.5))",
            ".foregroundColor(isSelected ? Color.white : Color(UIColor.secondaryLabel))")
        if s != o:
            f.write_text(s, encoding="utf-8", newline="\n")
            changed.append(str(f) + " (tint)")

# ClashRateSparkline: Canvas -> GeometryReader
spark = pathlib.Path("apple/ClashClientUI/Sources/ClashClientUI/Components/ClashRateSparkline.swift")
if spark.exists():
    body = """import SwiftUI

// iOS 14: Canvas is iOS 15+; draw the same sparkline with GeometryReader + Path.
struct ClashRateSparkline: View {
    struct Series {
        let values: [Double]
        let tint: Color
    }

    let series: [Series]

    var body: some View {
        GeometryReader { geo in
            let size = geo.size
            ZStack {
                ForEach(Array(series.enumerated()), id: \\.offset) { _, entry in
                    if entry.values.count >= 2 {
                        let step = size.width / CGFloat(entry.values.count - 1)
                        let line = Path { line in
                            for (index, value) in entry.values.enumerated() {
                                let point = CGPoint(
                                    x: CGFloat(index) * step,
                                    y: size.height - CGFloat(value) * size.height
                                )
                                index == 0
                                    ? line.move(to: point)
                                    : line.addLine(to: point)
                            }
                        }
                        let fill = Path { p in
                            p.addPath(line)
                            p.addLine(to: CGPoint(x: size.width, y: size.height))
                            p.addLine(to: CGPoint(x: 0, y: size.height))
                            p.closeSubpath()
                        }
                        fill.fill(
                            LinearGradient(
                                colors: [
                                    entry.tint.opacity(0.24),
                                    entry.tint.opacity(0.02),
                                ],
                                startPoint: .zero,
                                endPoint: UnitPoint(x: 0, y: 1)
                            )
                        )
                        line.stroke(entry.tint.opacity(0.9), lineWidth: 1.5)
                    }
                }
            }
        }
        .drawingGroup()
    }
}
"""
    spark.write_text(body, encoding="utf-8", newline="\n")
    changed.append("ClashRateSparkline (Canvas->Path)")

replace_in("apple/ClashClientUI/Sources/ClashClientUI/Design/ClashSubscriptionUsageFormat.swift", [
    ("""    public static func expiryDay(_ expire: Int64, locale: Locale, timeZone: TimeZone = .current) -> String {
        var style = Date.FormatStyle(date: .abbreviated, time: .omitted).locale(locale)
        style.timeZone = timeZone
        style.calendar = Calendar(identifier: .gregorian)
        style.calendar.timeZone = timeZone
        return Date(timeIntervalSince1970: TimeInterval(expire)).formatted(style)
    }""",
     """    public static func expiryDay(_ expire: Int64, locale: Locale, timeZone: TimeZone = .current) -> String {
        let formatter = DateFormatter()
        formatter.dateStyle = .medium
        formatter.timeStyle = .none
        formatter.locale = locale
        formatter.timeZone = timeZone
        formatter.calendar = Calendar(identifier: .gregorian)
        return formatter.string(from: Date(timeIntervalSince1970: TimeInterval(expire)))
    }"""),
])

replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Activity/ClashActivityDetailViews.swift", [
    ("""    static func timeStyle(locale: Locale) -> Date.FormatStyle {
        Date.FormatStyle(date: .omitted, time: .standard, locale: locale)
    }""",
     """    static func timeStyle(locale: Locale) -> DateFormatter {
        let formatter = DateFormatter()
        formatter.dateStyle = .none
        formatter.timeStyle = .medium
        formatter.locale = locale
        return formatter
    }"""),
    ("time: Date.FormatStyle\n    ) -> ClashActivityRowText {", "time: DateFormatter\n    ) -> ClashActivityRowText {"),
    ("time: moment.map { time.format($0) }", "time: moment.map { time.string(from: $0) }"),
    ("private var time: (locale: Locale, style: Date.FormatStyle)?",
     "private var time: (locale: Locale, style: DateFormatter)?"),
])

replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Module/ClashModuleDetailView.swift", [
    ("""    init(unhyphenated value: String) {
        var text = AttributedString(value)
        text.languageIdentifier = "zxx"
        self.init(text)
    }""",
     """    init(unhyphenated value: String) {
        self.init(verbatim: value)
    }"""),
    ("""    nonisolated static func linked(_ authors: [Author]) -> AttributedString {
        var text = AttributedString()
        for (index, author) in authors.enumerated() {
            if index > 0 { text += AttributedString(", ") }
            var name = AttributedString(author.name)
            name.link = author.link
            text += name
        }
        return text
    }""",
     """    nonisolated static func linked(_ authors: [Author]) -> String {
        return authors.map { $0.name }.joined(separator: ", ")
    }"""),
    ("Text(Self.linked(authors))", "Text(verbatim: Self.linked(authors))"),
    ("""                TextField(text: nameText(snapshot, ownName: ownName),
                          prompt: Text(verbatim: ownName)) {
                    Text("Name")
                }""",
     """                TextField(ownName, text: nameText(snapshot, ownName: ownName))"""),
    ("                Button(role: destructive ? .destructive : nil) {", "                Button {"),
])

mdf = pathlib.Path("apple/ClashClientUI/Sources/ClashClientUI/Features/Module/ClashModuleDetailView.swift")
if mdf.exists():
    s = mdf.read_text(encoding="utf-8")
    if "expiryFormatter: DateFormatter" not in s:
        s = s.replace(
            "    nonisolated static func linked(",
            """    nonisolated static let expiryFormatter: DateFormatter = {
        let formatter = DateFormatter()
        formatter.dateStyle = .medium
        formatter.timeStyle = .short
        return formatter
    }()

    nonisolated static func linked(""", 1)
        changed.append("ModuleDetail expiryFormatter")
    s = s.replace("Text(updated, format: Date.FormatStyle(date: .abbreviated, time: .shortened))",
                  "Text(Self.expiryFormatter.string(from: updated))")
    mdf.write_text(s, encoding="utf-8", newline="\n")


# --- swift-version-specific fixes surfaced by the iOS14 target ---
replace_in("apple/ClashClient/Extension/Module/ModuleRewriteProgram.swift", [
    ("""    private struct JQBuild {
        private var byFile: [String: ModuleJQ.Program] = [:]""",
     """    private struct JQBuild {
        init(room: ModuleProgramRoom) { self.room = room }

        private var byFile: [String: ModuleJQ.Program] = [:]"""),
])

replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Tunnel/ClashTunnelRouteShaping.swift", [
    ("""    private static func samePrefix(_ a: [UInt8], _ b: [UInt8], _ length: Int) -> Bool {
        a.count == b.count && (0..<min(length, a.count * 8)).allSatisfy { (a[$0 / 8] ^ b[$0 / 8]) & UInt8(0x80 >> ($0 % 8)) == 0 }
    }""",
     """    private static func samePrefix(_ a: [UInt8], _ b: [UInt8], _ length: Int) -> Bool {
        guard a.count == b.count else { return false }
        let bitCount = min(length, a.count * 8)
        for i in 0..<bitCount {
            let differingBits = a[i / 8] ^ b[i / 8]
            let mask = UInt8(0x80 >> (i % 8))
            if differingBits & mask != 0 { return false }
        }
        return true
    }"""),
])


replace_in("apple/ClashClientUI/Sources/ClashClientUI/Components/ClashSelectionMark.swift", [
    (".foregroundColor(tint.map(AnyShapeStyle.init) ?? Color.tint)",
     ".foregroundColor(tint ?? Color.tint)"),
])


# --- batch 2 ---
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Components/ClashMacSettingsRow.swift", [
    ("TextField(placeholder, text: $text)", "TextField(prompt, text: $text)"),
])
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Navigation/ClashRootSidebarRow.swift", [
    ("contentStyle: AnyShapeStyle {", "contentStyle: Color {"),
    (": AnyShapeStyle {", ": Color {"),
])
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP:
            continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = s2.replace(".map(AnyShapeStyle.init) ?? Color.tint", " ?? Color.tint")
        s2 = s2.replace(".map(Color.init) ?? Color.tint", " ?? Color.tint")
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (anystyle-map)")




# fix empty #if os(iOS) blocks after textInputAutocapitalization drop
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP:
            continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        # remove empty conditional blocks
        s2 = re.sub(r"#if os\(iOS\)\s*\n\s*#endif\s*\n", "", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (empty #if)")

# disambiguate .visible in compatConfirmationDialog callsites (all files with compatConfirmationDialog)
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP:
            continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        if "compatConfirmationDialog(" in s2:
            s2 = re.sub(r"titleVisibility:\s*\.(visible|hidden|automatic)\b", r"titleVisibility: CompatVisibility.\1", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (vis disambig)")


# ExtensionProvider.swift: enforceRoutes iOS 14.2 guard
replace_in("apple/ClashClient/Extension/ExtensionProvider.swift", [
    ("        let enforceRoutes = tunnelProvider.protocolConfiguration.enforceRoutes",
     """        let enforceRoutes: Bool
        if #available(iOS 14.2, *) {
            enforceRoutes = tunnelProvider.protocolConfiguration.enforceRoutes
        } else {
            enforceRoutes = false
        }"""),
])

# ModuleTLS.swift: SecTrustCopyCertificateChain iOS 15 fallback
replace_in("apple/ClashClient/Extension/Module/ModuleTLS.swift", [
    ("""    static func chain(of trust: SecTrust, contains fingerprint: String) -> Bool {
        let chain = (SecTrustCopyCertificateChain(trust) as? [SecCertificate]) ?? []
        return chain.contains { ModuleCertificateFingerprint.sha256(SecCertificateCopyData($0) as Data) == fingerprint }
    }""",
     """    static func chain(of trust: SecTrust, contains fingerprint: String) -> Bool {
        let certs: [SecCertificate]
        if #available(iOS 15.0, *) {
            certs = (SecTrustCopyCertificateChain(trust) as? [SecCertificate]) ?? []
        } else {
            certs = (0..<SecTrustGetCertificateCount(trust)).compactMap { SecTrustGetCertificateAtIndex(trust, $0) }
        }
        return certs.contains { ModuleCertificateFingerprint.sha256(SecCertificateCopyData($0) as Data) == fingerprint }
    }"""),
])

# ModuleRewriteProgram.swift: JQBuild init
replace_in("apple/ClashClient/Extension/Module/ModuleRewriteProgram.swift", [
    ("""    private struct JQBuild {
        private var byFile: [String: ModuleJQ.Program] = [:]""",
     """    private struct JQBuild {
        init(room: ModuleProgramRoom) { self.room = room }

        private var byFile: [String: ModuleJQ.Program] = [:]"""),
])

# ClashTunnelRouteShaping.swift: type-check timeout
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Tunnel/ClashTunnelRouteShaping.swift", [
    ("""    private static func samePrefix(_ a: [UInt8], _ b: [UInt8], _ length: Int) -> Bool {
        a.count == b.count && (0..<min(length, a.count * 8)).allSatisfy { (a[$0 / 8] ^ b[$0 / 8]) & UInt8(0x80 >> ($0 % 8)) == 0 }
    }""",
     """    private static func samePrefix(_ a: [UInt8], _ b: [UInt8], _ length: Int) -> Bool {
        guard a.count == b.count else { return false }
        let bitCount = min(length, a.count * 8)
        for i in 0..<bitCount {
            let differingBits = a[i / 8] ^ b[i / 8]
            let mask = UInt8(0x80 >> (i % 8))
            if differingBits & mask != 0 { return false }
        }
        return true
    }"""),
])

# ===== ClashClientKit: CloudKit + String(localized) iOS 14 fixes =====

# Create Compat14Kit.swift in ClashClientKit
import shutil
_kit_src = pathlib.Path("scripts/Compat14Kit.swift")
_kit_dst = pathlib.Path("apple/ClashClientKit/Sources/ClashClientKit/Compat14Kit.swift")
if _kit_src.exists():
    shutil.copy(str(_kit_src), str(_kit_dst))
    print("Compat14Kit.swift copied to ClashClientKit")

# Replace CloudKit async API calls with compat wrappers
replace_in("apple/ClashClientKit/Sources/ClashClientKit/CloudKitBackupRecordSink.swift", [
    ("""            _ = try await container.privateCloudDatabase.modifyRecords(
                saving: [record], deleting: [], savePolicy: .allKeys, atomically: true
            )""",
     """            try await container.privateCloudDatabase.compatModifyRecords(saving: [record], deleting: [])"""),
    ("""            _ = try await container.privateCloudDatabase.modifyRecords(
                saving: [], deleting: [CKRecord.ID(recordName: installID)], savePolicy: .allKeys, atomically: true
            )""",
     """            try await container.privateCloudDatabase.compatModifyRecords(saving: [], deleting: [CKRecord.ID(recordName: installID)])"""),
])

replace_in("apple/ClashClientKit/Sources/ClashClientKit/CloudKitBackupRecordSource.swift", [
    ("""            let (matches, _) = try await container.privateCloudDatabase.records(
                matching: query, desiredKeys: BackupRecordSchema.summaryKeys, resultsLimit: 50
            )
            let summaries = matches.compactMap { _, result -> BackupRecordSummary? in
                guard case .success(let record) = result else { return nil }
                return Self.summary(from: record)
            }
            return summaries.sorted { ($0.exportedAt ?? .distantPast) > ($1.exportedAt ?? .distantPast) }""",
     """            let matches = try await container.privateCloudDatabase.compatRecords(matching: query, desiredKeys: BackupRecordSchema.summaryKeys, resultsLimit: 50)
            let summaries = matches.map { Self.summary(from: $0) }
            return summaries.sorted { ($0.exportedAt ?? .distantPast) > ($1.exportedAt ?? .distantPast) }"""),
])

# Replace String(localized:) calls with NSLocalizedString
for _f in pathlib.Path("apple/ClashClientKit").rglob("*.swift"):
    if _f.name == "Compat14Kit.swift":
        continue
    _s = _f.read_text(encoding="utf-8")
    _s2 = _s.replace('String(localized: "', 'NSLocalizedString("')
    # Fix closing: NSLocalizedString("key") -> NSLocalizedString("key", tableName: nil, bundle: .main, value: "key", comment: "")
    # Actually simpler: just use the shim init which is already available
    # The shim adds String(localized:) for iOS 14 — no need to replace call sites
    # Just leave the call sites as-is; the shim init handles them
    pass

# Fix Button(role:) calls — replace role param
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP:
            continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        # Button(role: .destructive) { ... } -> Button { ... }
        s2 = re.sub(r"Button\(role:\s*\.\w+\)\s*\{", "Button {", s2)
        # Button("title", role: .destructive, action: ...) -> Button("title", action: ...)
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*,\s*action:", r"\1, action:", s2)
        # Button("title", role: .destructive) { ... } -> Button("title") { ... }
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*\)\s*\{", r"\1) {", s2)
        # Fix .background(.bar) and .background(.thinMaterial) etc
        s2 = s2.replace(".background(.bar)", ".background(Color(UIColor.systemBackground))")
        s2 = s2.replace(".fill(.bar)", ".fill(Color(UIColor.systemBackground))")
        # Fix Color(uiColor:) -> Color(UIColor)
        s2 = s2.replace("Color(uiColor: ", "Color(UIColor(")
        # Fix symbolRenderingMode(.palette) — just remove it
        s2 = re.sub(r"\.symbolRenderingMode\(\.\w+\)", "", s2)
        # Fix controlGroupStyle(.navigation) — just remove it
        s2 = re.sub(r"\.controlGroupStyle\(\.\w+\)", "", s2)
        # Fix .navigationSplitViewStyle(.balanced) — just remove it
        s2 = re.sub(r"\.navigationSplitViewStyle\(\.\w+\)", "", s2)
        # Fix .formatted(.number.locale(...)) -> ClashCopy.count
        s2 = re.sub(r"(\w+)\.formatted\(\.number\.locale\((\w+)\)\)", r"ClashCopy.count(\1, locale: \2)", s2)
        # Fix Date.FormatStyle usage
        s2 = s2.replace("Date.FormatStyle(date: .abbreviated, time: .shortened)", "DateFormatter()")
        s2 = s2.replace("Date.FormatStyle(date: .omitted, time: .standard, locale: locale)", "DateFormatter()")
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (batch fixes)")

# ===== Remaining iOS 15+ API fixes =====

# Fix Date.FormatStyle usage
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Design/ClashSubscriptionUsageFormat.swift", [
    ("""    static func timeStyle(locale: Locale) -> Date.FormatStyle {
        Date.FormatStyle(date: .omitted, time: .standard, locale: locale)
    }""",
     """    static func timeStyle(locale: Locale) -> DateFormatter {
        let formatter = DateFormatter()
        formatter.dateStyle = .none
        formatter.timeStyle = .medium
        formatter.locale = locale
        return formatter
    }"""),
    ("time: Date.FormatStyle\n    ) -> ClashActivityRowText {", "time: DateFormatter\n    ) -> ClashActivityRowText {"),
    ("time: moment.map { time.format($0) }", "time: moment.map { time.string(from: $0) }"),
    ("private var time: (locale: Locale, style: Date.FormatStyle)?", "private var time: (locale: Locale, style: DateFormatter)?"),
])

# Fix submitLabel / textInputAutocapitalization / monospacedDigit / monospaced
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = re.sub(r"\.submitLabel\(\.\w+\)", "", s2)
        s2 = re.sub(r"\.textInputAutocapitalization\(\.\w+\)", "", s2)
        s2 = re.sub(r"\.monospacedDigit\(\)", "", s2)
        s2 = re.sub(r"\.monospaced\(\)", "", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (cosmetic)")

# Fix TextField init forms
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Profiles/ClashConfigurationCreationView.swift", [
    ("""        TextField(
            text: text,
            prompt: Text(placeholder)
        )""",
     """        TextField("", text: text)"""),
])
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Module/ClashModuleSettingsSection.swift", [
    ("""                TextField(text: text(for: row.id),
                          prompt: Text(placeholder),
                          label: {})""",
     """                TextField("", text: text(for: row.id))"""),
])

# Fix Button role init
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = re.sub(r"Button\(role:\s*\.\w+\)\s*\{", "Button {", s2)
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*,\s*action:", r"\1, action:", s2)
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*\)\s*\{", r"\1) {", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (button role)")

# Fix Color.systemColor usage
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        
        
        
        
        s2 = s2.replace(".fill(.bar)", ".fill(Color(UIColor.systemBackground))")
        s2 = s2.replace(".background(.bar)", ".background(Color(UIColor.systemBackground))")
        s2 = s2.replace("Color(uiColor: ", "Color(UIColor(")
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (colors)")

# Fix ClashEditing message closure
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Components/ClashEditing.swift", [
    ("""        } message: {
            if let message { Text(clash: message) }
        }""",
     """        } message: {
            if let msg = message { Text(clash: msg) }
        }"""),
])

# ===== Fix remaining iOS 15+ API issues =====

# Fix .foregroundColor(.secondary) -> .foregroundColor(Color.secondary)
# This makes .secondary resolve to Color.secondary (iOS 13+) instead of HierarchicalShapeStyle.secondary (iOS 15+)
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = s2.replace(".foregroundColor(.secondary)", ".foregroundColor(Color.secondary)")
        s2 = s2.replace(".foregroundColor(.primary)", ".foregroundColor(Color.primary)")
        s2 = s2.replace(".foregroundColor(.tertiary)", ".foregroundColor(Color.tertiary)")
        s2 = s2.replace(".foregroundColor(.quaternary)", ".foregroundColor(Color.quaternary)")
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (fg color fixes)")

# Fix Date.FormatStyle in ClashSubscriptionUsageFormat
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Design/ClashSubscriptionUsageFormat.swift", [
    ("""    static func timeStyle(locale: Locale) -> Date.FormatStyle {
        Date.FormatStyle(date: .omitted, time: .standard, locale: locale)
    }""",
     """    static func timeStyle(locale: Locale) -> DateFormatter {
        let formatter = DateFormatter()
        formatter.dateStyle = .none
        formatter.timeStyle = .medium
        formatter.locale = locale
        return formatter
    }"""),
    ("time: Date.FormatStyle\n    ) -> ClashActivityRowText {", "time: DateFormatter\n    ) -> ClashActivityRowText {"),
    ("time: moment.map { time.format($0) }", "time: moment.map { time.string(from: $0) }"),
    ("private var time: (locale: Locale, style: Date.FormatStyle)?", "private var time: (locale: Locale, style: DateFormatter)?"),
])

# Fix Button role init
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = re.sub(r"Button\(role:\s*\.\w+\)\s*\{", "Button {", s2)
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*,\s*action:", r"\1, action:", s2)
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*\)\s*\{", r"\1) {", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (button role)")

# Fix TextField init(text:prompt:label:)
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Module/ClashModuleSettingsSection.swift", [
    ("""                TextField(text: text(for: row.id),
                          prompt: Text(placeholder),
                          label: {})""",
     """                TextField("", text: text(for: row.id))"""),
])
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Profiles/ClashConfigurationCreationView.swift", [
    ("""        TextField(
            text: text,
            prompt: Text(placeholder)
        )""",
     """        TextField("", text: text)"""),
])

# Fix textInputAutocapitalization
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = re.sub(r"\.textInputAutocapitalization\(\.\w+\)", "", s2)
        s2 = re.sub(r"\.submitLabel\(\.\w+\)", "", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (cosmetic)")

# Fix Date.formatted(.relative(...)) -> RelativeDateTimeFormatter
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Profiles/ClashProfilesView.swift", [
    ("Date(timeIntervalSince1970: TimeInterval(expire)).formatted(.relative(presentation: .numeric, unitsStyle: .wide))",
     "ClashCopy.relativeDate(from: Date(timeIntervalSince1970: TimeInterval(expire)))"),
])

# Fix background(_:in:fillStyle:) — iOS 15+
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = re.sub(r"\.background\(\.bar,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", s2)
        s2 = re.sub(r"\.background\(Color\.systemBackground,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (background in)")

# Fix main actor isolation — wrap in MainActor.run
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/DNS/ClashDNSView.swift", [
    ("await refresh()", "await MainActor.run { await refresh() }"),
])
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Profiles/ClashTowerRulesView.swift", [
    ("await load()", "await MainActor.run { await load() }"),
])

# ===== Robust regex fixes for remaining iOS 15+ APIs =====

import re

for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2

        # Fix Date.FormatStyle -> DateFormatter (robust regex)
        s2 = re.sub(r"Date\.FormatStyle\(date:\s*\.(\w+),\s*time:\s*\.(\w+)(?:,\s*locale:\s*\w+)?\)", 
                     r"DateFormatter()", s2)
        s2 = re.sub(r"time:\s*Date\.FormatStyle", "time: DateFormatter", s2)
        s2 = s2.replace("time.format($0)", "time.string(from: $0)")
        s2 = s2.replace("style: Date.FormatStyle", "style: DateFormatter")

        # Fix .foregroundColor(.secondary) -> .foregroundColor(Color.secondary)
        s2 = s2.replace(".foregroundColor(.secondary)", ".foregroundColor(Color.secondary)")
        s2 = s2.replace(".foregroundColor(.primary)", ".foregroundColor(Color.primary)")
        s2 = s2.replace(".foregroundColor(.tertiary)", ".foregroundColor(Color.tertiary)")
        s2 = s2.replace(".foregroundColor(.quaternary)", ".foregroundColor(Color.quaternary)")

        # Fix Button role init (robust regex)
        s2 = re.sub(r"Button\(role:\s*\.(\w+)\)\s*\{", "Button {", s2)
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.(\w+)\s*,\s*action:", r"\1, action:", s2)
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.(\w+)\s*\)\s*\{", r"\1) {", s2)

        # Fix TextField init(text:prompt:label:) -> TextField("", text:)
        s2 = re.sub(r"TextField\(\s*text:\s*([^,]+),\s*prompt:\s*Text\([^)]+\),\s*label:\s*\{\s*\}\s*\)",
                     r'TextField("", text: \1)', s2)
        s2 = re.sub(r"TextField\(\s*text:\s*([^,]+),\s*prompt:\s*Text\([^)]+\)\s*\)",
                     r'TextField("", text: \1)', s2)

        # Fix textInputAutocapitalization / submitLabel (remove)
        s2 = re.sub(r"\.textInputAutocapitalization\(\.\w+\)", "", s2)
        s2 = re.sub(r"\.submitLabel\(\.\w+\)", "", s2)

        # Fix Date.formatted(.relative(...)) -> RelativeDateTimeFormatter
        s2 = re.sub(r"Date\(timeIntervalSince1970:\s*TimeInterval\((\w+)\)\)\.formatted\(\.relative\([^)]+\)\)",
                     r"ClashCopy.relativeDate(from: Date(timeIntervalSince1970: TimeInterval(\1)))", s2)

        # Fix background(_:in:fillStyle:) -> background(color)
        s2 = re.sub(r"\.background\(\.bar,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", s2)
        s2 = re.sub(r"\.background\(Color\.systemBackground,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", s2)

        # Fix main actor isolation — wrap in MainActor.run
        s2 = s2.replace("await refresh()", "await MainActor.run { await refresh() }")
        s2 = s2.replace("await load()", "await MainActor.run { await load() }")

        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (robust fixes)")

# ===== Precise fixes for remaining errors =====

# Fix ClashSubscriptionUsageFormat.swift — Date.FormatStyle
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Design/ClashSubscriptionUsageFormat.swift", [
    ("Date.FormatStyle(date: .omitted, time: .standard, locale: locale)", "DateFormatter()"),
    ("time: Date.FormatStyle", "time: DateFormatter"),
    ("time.format($0)", "time.string(from: $0)"),
    ("style: Date.FormatStyle", "style: DateFormatter"),
])

# Fix ClashActivityDetailViews.swift — Date.FormatStyle
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Activity/ClashActivityDetailViews.swift", [
    ("Date.FormatStyle(date: .omitted, time: .standard, locale: locale)", "DateFormatter()"),
    ("Date.FormatStyle(date: .abbreviated, time: .shortened)", "DateFormatter()"),
    ("time: Date.FormatStyle", "time: DateFormatter"),
    ("time.format($0)", "time.string(from: $0)"),
    ("style: Date.FormatStyle", "style: DateFormatter"),
])

# Fix ClashProfilesView.swift — .formatted(.relative)
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Profiles/ClashProfilesView.swift", [
    (".formatted(.relative(presentation: .numeric, unitsStyle: .wide))", ".formatted(date: .abbreviated, time: .omitted)"),
])

# Fix ClashTowerRulesView.swift — .formatted(.relative) and background(_:in:)
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Profiles/ClashTowerRulesView.swift", [
    (".formatted(.relative(presentation: .numeric, unitsStyle: .wide))", ".formatted(date: .abbreviated, time: .omitted)"),
])

# Fix TextField init forms
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Profiles/ClashConfigurationCreationView.swift", [
    ("""        TextField(
            text: text,
            prompt: Text(placeholder)
        )""",
     """        TextField("", text: text)"""),
])
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Module/ClashModuleSettingsSection.swift", [
    ("""                TextField(text: text(for: row.id),
                          prompt: Text(placeholder),
                          label: {})""",
     """                TextField("", text: text(for: row.id))"""),
])

# Fix ClashModuleDetailView.swift — TextField init
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Module/ClashModuleDetailView.swift", [
    ("""                TextField(text: nameText(snapshot, ownName: ownName),
                          prompt: Text(verbatim: ownName)) {
                    Text("Name")
                }""",
     """                TextField("", text: nameText(snapshot, ownName: ownName))"""),
])

# Fix Button role init
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = re.sub(r"Button\(role:\s*\.\w+\)\s*\{", "Button {", s2)
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*,\s*action:", r"\1, action:", s2)
        s2 = re.sub(r"(Button\([^)]*?),\s*role:\s*\.\w+\s*\)\s*\{", r"\1) {", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (button role)")

# Fix textInputAutocapitalization / submitLabel
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = re.sub(r"\.textInputAutocapitalization\(\.\w+\)", "", s2)
        s2 = re.sub(r"\.submitLabel\(\.\w+\)", "", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (cosmetic)")

# Fix background(_:in:fillStyle:)
for d2 in dirs:
    for f2 in d2.rglob("*.swift"):
        if f2.name in SKIP: continue
        s2 = f2.read_text(encoding="utf-8")
        o2 = s2
        s2 = re.sub(r"\.background\(\.bar,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", s2)
        s2 = re.sub(r"\.background\(Color\.systemBackground,\s*in:\s*\w+\)", ".background(Color(UIColor.systemBackground))", s2)
        if s2 != o2:
            f2.write_text(s2, encoding="utf-8", newline="\n")
            changed.append(str(f2) + " (background)")

# Fix main actor isolation
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/DNS/ClashDNSView.swift", [
    ("await refresh()", "await MainActor.run { await refresh() }"),
])
replace_in("apple/ClashClientUI/Sources/ClashClientUI/Features/Profiles/ClashTowerRulesView.swift", [
    ("await load()", "await MainActor.run { await load() }"),
])

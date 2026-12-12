// Compat14.swift — iOS 14 deployment-target compatibility shims
// Compiled only for iOS targets; on iOS 14 the native iOS15+ SwiftUI APIs do
// not exist, so these same-name shims supply iOS14-equivalent behavior.
#if os(iOS)
import SwiftUI
import UIKit

// MARK: - Visibility (iOS 15+ native; absent on 14)
public enum CompatVisibility {
    case automatic, visible, hidden
}

// MARK: - Color.tint (iOS 15+ static)
extension Color {
    public static var tint: Color { Color(UIColor.systemBlue) }
}

// MARK: - VerticalEdge / HorizontalEdge (iOS 15+ on View.safeAreaInset)
public enum VerticalEdge { case top, bottom }
public enum HorizontalEdge { case leading, trailing }

// MARK: - DynamicTypeSize (iOS 15+) — module-local shadow type
public enum DynamicTypeSize {
    case xSmall, small, medium, large, xLarge, xxLarge, xxxLarge
    case accessibility1, accessibility2, accessibility3, accessibility4, accessibility5

    public var isAccessibilitySize: Bool {
        switch self {
        case .accessibility1, .accessibility2, .accessibility3, .accessibility4, .accessibility5: return true
        default: return false
        }
    }
}

extension DynamicTypeSize: Comparable {
    private var order: Int {
        switch self {
        case .xSmall: return 0
        case .small: return 1
        case .medium: return 2
        case .large: return 3
        case .xLarge: return 4
        case .xxLarge: return 5
        case .xxxLarge: return 6
        case .accessibility1: return 7
        case .accessibility2: return 8
        case .accessibility3: return 9
        case .accessibility4: return 10
        case .accessibility5: return 11
        }
    }
    public static func < (a: DynamicTypeSize, b: DynamicTypeSize) -> Bool { a.order < b.order }
}

extension EnvironmentValues {
    public var dynamicTypeSize: DynamicTypeSize {
        get { .large }
        set {}
    }
}

// MARK: - compatBackground / compatOverlay (replaces iOS15 background/overlay(alignment:content:))
extension View {
    @ViewBuilder
    public func compatBackground<V: View>(alignment: Alignment = .center, @ViewBuilder content: () -> V) -> some View {
        self.background(ZStack(alignment: alignment) { content() })
    }
    @ViewBuilder
    public func compatOverlay<V: View>(alignment: Alignment = .center, @ViewBuilder content: () -> V) -> some View {
        self.overlay(ZStack(alignment: alignment) { content() })
    }
}

// MARK: - swipeActions (iOS 15+) — degrade to no swipe actions
extension View {
    public func compatSwipeActions<V: View>(edge: HorizontalEdge = .trailing, allowsFullSwipe: Bool = true, @ViewBuilder actions: () -> V) -> some View { self }
}

// MARK: - Text.monospaced() / monospacedDigit() (iOS 15+) — visual no-op
extension Text {
    public func monospaced() -> Text { self }
    public func monospacedDigit() -> Text { self }
}

// MARK: - Font.monospaced() (iOS 15+) — visual no-op
extension Font {
    public func monospaced() -> Font { self }
    public func monospacedDigit() -> Font { self }
}

// MARK: - onSubmit (iOS 15+) — no-op
public struct CompatSubmitTriggers {
    public static var text: CompatSubmitTriggers { CompatSubmitTriggers() }
    public static var search: CompatSubmitTriggers { CompatSubmitTriggers() }
}

extension View {
    public func compatOnSubmit(of triggers: CompatSubmitTriggers = .text, _ action: @escaping () -> Void) -> some View { self }
}

// MARK: - Date.formatted(date:time:) (iOS 15+ FormatStyle) — DateFormatter fallback
public enum CompatDateFormatStyle: Sendable { case numeric, abbreviated, long, complete }
public enum CompatTimeFormatStyle: Sendable { case omitted, shortened, short, standard, medium, complete }

extension Date {
    public func compatFormatted(date: CompatDateFormatStyle, time: CompatTimeFormatStyle) -> String {
        let formatter = DateFormatter()
        switch date {
        case .numeric: formatter.dateStyle = .short
        case .abbreviated: formatter.dateStyle = .medium
        case .long: formatter.dateStyle = .long
        case .complete: formatter.dateStyle = .full
        }
        switch time {
        case .omitted: formatter.timeStyle = .none
        case .shortened: formatter.timeStyle = .short
        case .short: formatter.timeStyle = .short
        case .standard: formatter.timeStyle = .medium
        case .medium: formatter.timeStyle = .medium
        case .complete: formatter.timeStyle = .long
        }
        return formatter.string(from: self)
    }
}

// MARK: - tint (iOS 15+ View.tint; Color-based)
extension View {
    @ViewBuilder
    public func compatTint(_ color: Color?) -> some View { self.accentColor(color) }
}

// MARK: - textSelection (iOS 15+)
public enum CompatTextSelection {
    case enabled
}

extension View {
    public func textSelection(_ selection: CompatTextSelection) -> some View { self }
}

// MARK: - searchable (iOS 15+) — degrade to no-op on iOS 14
extension View {
    public func compatSearchable(text: Binding<String>, placement: Any? = nil, prompt: Any? = nil) -> some View { self }
}

// MARK: - refreshable / interactiveDismissDisabled (iOS 15+)
extension View {
    public func compatRefreshable(action: @escaping () async -> Void) -> some View { self }
    public func compatInteractiveDismissDisabled(_ disabled: Bool = true) -> some View { self }
}

// MARK: - safeAreaInset (iOS 15+) — degrade (content rendered without inset)
extension View {
    @ViewBuilder
    public func compatSafeAreaInset<V: View>(edge: VerticalEdge, alignment: HorizontalAlignment = .center, spacing: CGFloat? = nil, @ViewBuilder content: (EdgeInsets) -> V) -> some View { self }
    @ViewBuilder
    public func compatSafeAreaInset<V: View>(edge: VerticalEdge, alignment: HorizontalAlignment = .center, spacing: CGFloat? = nil, @ViewBuilder content: () -> V) -> some View { self }
    @ViewBuilder
    public func compatSafeAreaInset<V: View>(edge: HorizontalEdge, alignment: VerticalAlignment = .center, spacing: CGFloat? = nil, @ViewBuilder content: (EdgeInsets) -> V) -> some View { self }
    @ViewBuilder
    public func compatSafeAreaInset<V: View>(edge: HorizontalEdge, alignment: VerticalAlignment = .center, spacing: CGFloat? = nil, @ViewBuilder content: () -> V) -> some View { self }
}

// MARK: - task / task(id:) (iOS 15+)
extension View {
    public func compatTask(priority: TaskPriority = .userInitiated, _ action: @escaping () async -> Void) -> some View {
        self.onAppear { Task { await action() } }
    }
    public func compatTask<T: Equatable>(id: T, priority: TaskPriority = .userInitiated, _ action: @escaping () async -> Void) -> some View {
        self.onAppear { Task { await action() } }
            .onChange(of: id) { _ in Task { await action() } }
    }
}

// MARK: - badge (iOS 15+)
extension View {
    public func badge(_ count: Int?) -> some View { self }
    public func badge(_ label: Text?) -> some View { self }
    public func badge(_ key: LocalizedStringKey) -> some View { self }
    public func badge<S>(_ label: S) -> some View where S: StringProtocol { self }
}

// MARK: - presentationDetents / presentationBackground (iOS 16+)
public enum PresentationDetent: Hashable {
    case medium, large, height(CGFloat), fraction(CGFloat)
}

extension View {
    public func compatPresentationDetents(_ detents: Set<PresentationDetent>) -> some View { self }
    public func compatPresentationDetents(_ detents: Set<PresentationDetent>, selection: Binding<PresentationDetent>) -> some View { self }
    public func presentationDragIndicator(_ visibility: CompatVisibility) -> some View { self }
    public func compatPresentationBackground<S: ShapeStyle>(_ style: S) -> some View { self }
    public func presentationCornerRadius(_ radius: CGFloat?) -> some View { self }
}

// MARK: - Button styles (iOS 15+ .bordered / .borderedProminent / .borderless)
public struct CompatBorderedProminentButtonStyle: ButtonStyle {
    public init() {}
    public func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.body.weight(.semibold))
            .foregroundColor(.white)
            .padding(.horizontal, 14).padding(.vertical, 8)
            .background(Color.accentColor.opacity(configuration.isPressed ? 0.6 : 1.0))
            .cornerRadius(8)
    }
}

public struct CompatBorderedButtonStyle: ButtonStyle {
    public init() {}
    public func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.body.weight(.semibold))
            .foregroundColor(Color.accentColor)
            .padding(.horizontal, 14).padding(.vertical, 8)
            .background(Color.accentColor.opacity(configuration.isPressed ? 0.18 : 0.12))
            .cornerRadius(8)
    }
}

public struct CompatBorderlessButtonStyle: ButtonStyle {
    public init() {}
    public func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .foregroundColor(Color.accentColor)
            .opacity(configuration.isPressed ? 0.5 : 1.0)
    }
}

// MARK: - ControlGroup (iOS 15+)
public struct ControlGroup<Content: View>: View {
    let content: Content
    public init(@ViewBuilder content: () -> Content) { self.content = content() }
    public var body: some View {
        HStack(spacing: 0) {
            content
            Divider()
        }
        .background(Color.secondary.opacity(0.12))
        .cornerRadius(8)
    }
}

// MARK: - FocusState (iOS 15+)
public protocol CompatFocusDefault {
    static var compatFocusDefault: Self { get }
}

extension Bool: CompatFocusDefault { public static var compatFocusDefault: Bool { false } }
extension Int: CompatFocusDefault { public static var compatFocusDefault: Int { 0 } }
extension String: CompatFocusDefault { public static var compatFocusDefault: String { "" } }

final class FocusStateBox<Value> {
    var value: Value?
    var binding: Binding<Value>?
}

@propertyWrapper
public struct CompatFocusState<Value: Hashable & CompatFocusDefault> {
    let box = FocusStateBox<Value>()
    public init() {}

    public var wrappedValue: Value {
        get { box.value ?? Value.compatFocusDefault }
        nonmutating set { box.value = newValue; box.binding?.wrappedValue = newValue }
    }

    public var projectedValue: CompatFocusState<Value>.Binding {
        CompatFocusState<Value>.Binding(box: box)
    }

    public struct Binding {
        let box: FocusStateBox<Value>
        public var wrappedValue: Value {
            get { box.binding?.wrappedValue ?? (box.value ?? Value.compatFocusDefault) }
            nonmutating set { box.value = newValue; box.binding?.wrappedValue = newValue }
        }
    }
}

extension View {
    public func compatFocused(_ binding: CompatFocusState<Bool>.Binding) -> some View { self }
    public func compatFocused<Value>(_ binding: CompatFocusState<Value>.Binding, equals value: Value) -> some View { self }
}

// MARK: - LabeledContent (iOS 16+)
public struct LabeledContent<Label: View, Content: View>: View {
    private let _label: Label
    private let _content: Content
    public init(@ViewBuilder content: () -> Content, @ViewBuilder label: () -> Label) {
        self._label = label(); self._content = content()
    }
    public var body: some View {
        HStack(alignment: .firstTextBaseline) {
            _label.foregroundColor(.secondary)
            Spacer(minLength: 8)
            _content
        }
    }
}

extension LabeledContent where Label == Text {
    public init(_ titleKey: LocalizedStringKey, @ViewBuilder content: () -> Content) {
        self._label = Text(titleKey); self._content = content()
    }
    public init<S: StringProtocol>(_ title: S, @ViewBuilder content: () -> Content) {
        self._label = Text(title); self._content = content()
    }
    public init(_ titleKey: LocalizedStringKey, value: some StringProtocol) where Content == Text {
        self._label = Text(titleKey); self._content = Text(value)
    }
    public init<S: StringProtocol, V: StringProtocol>(_ title: S, value: V) where Content == Text {
        self._label = Text(title); self._content = Text(value)
    }
}

// MARK: - ShareLink (iOS 16+) — activity sheet fallback
public struct ShareLink<Label: View>: View {
    let text: String
    let label: Label
    public var body: some View {
        Button {
            presentShare(text)
        } label: { label }
    }

    public init(item: String, @ViewBuilder label: () -> Label) {
        self.text = item; self.label = label()
    }
    public init(item: URL, @ViewBuilder label: () -> Label) {
        self.text = item.absoluteString; self.label = label()
    }
    public init(_ titleKey: LocalizedStringKey, item: String, @ViewBuilder label: () -> Label) {
        self.text = item; self.label = label()
    }
}

public func presentShare(_ text: String) {
    let items: [Any] = { if let url = URL(string: text), text.lowercased().hasPrefix("http") { return [url] }; return [text] }()
    guard let cls = NSClassFromString("UIApplication") as? NSObject.Type,
          let app = cls.perform(NSSelectorFromString("sharedApplication"))?.takeUnretainedValue() as? NSObject,
          let sceneSet = app.perform(NSSelectorFromString("connectedScenes"))?.takeUnretainedValue() as? Set<NSObject>,
          let scene = sceneSet.first(where: { $0.responds(to: NSSelectorFromString("keyWindow")) }),
          let window = scene.perform(NSSelectorFromString("keyWindow"))?.takeUnretainedValue() as? UIWindow,
          let root = window.rootViewController else { return }
    let vc = UIActivityViewController(activityItems: items, applicationActivities: nil)
    var top = root
    while let p = top.presentedViewController { top = p }
    top.present(vc, animated: true)
}

// MARK: - NavigationPath / NavigationStack (iOS 16+) — functional NavigationView backport
public struct NavigationPath: Equatable, Hashable {
    var elements: [AnyHashable] = []
    public init() {}
    public init<S: Sequence>(_ seq: S) where S.Element: Hashable { elements = seq.map { AnyHashable($0) } }
    public mutating func append(_ value: some Hashable) { elements.append(AnyHashable(value)) }
    public mutating func removeLast(_ k: Int = 1) { elements.removeLast(min(k, elements.count)) }
    public var isEmpty: Bool { elements.isEmpty }
    public var count: Int { elements.count }
}

public final class CompatNavRegistry: ObservableObject, @unchecked Sendable {
    public static let shared = CompatNavRegistry()
    var destinations: [ObjectIdentifier: (AnyHashable) -> AnyView] = [:]
    func destination(for value: AnyHashable) -> AnyView? {
        destinations[ObjectIdentifier(type(of: value))]?(value)
    }
}

struct CompatNavPathKey: EnvironmentKey {
    static var defaultValue: Binding<[AnyHashable]>? { nil }
}

extension EnvironmentValues {
    var compatNavPath: Binding<[AnyHashable]>? {
        get { self[CompatNavPathKey.self] }
        set { self[CompatNavPathKey.self] = newValue }
    }
}

public struct NavigationStack<Content: View>: View {
    let content: Content
    let pathBinding: Binding<[AnyHashable]>?

    public init(@ViewBuilder content: () -> Content) {
        self.content = content(); self.pathBinding = nil
    }

    public init(path: Binding<NavigationPath>, @ViewBuilder content: () -> Content) {
        self.content = content()
        self.pathBinding = Binding(
            get: { path.wrappedValue.elements },
            set: { path.wrappedValue.elements = $0 }
        )
    }

    public init(path: Binding<[AnyHashable]>, @ViewBuilder content: () -> Content) {
        self.content = content(); self.pathBinding = path
    }

    public var body: some View {
        NavigationView {
            content
                .environment(\.compatNavPath, pathBinding)
                .background(Group {
                    if let pb = pathBinding {
                        CompatNavLinks(path: pb, prefix: 0)
                    }
                })
        }
        .navigationViewStyle(.stack)
    }
}

struct CompatNavLinks: View {
    @Binding var path: [AnyHashable]
    let prefix: Int

    var body: some View {
        if path.count > prefix {
            if path.indices.contains(prefix), let dest = CompatNavRegistry.shared.destination(for: path[prefix]) {
                NavigationLink(
                    isActive: Binding(
                        get: { path.count > prefix },
                        set: { if !$0 && path.count > prefix { path.removeLast(path.count - prefix) } }
                    ),
                    destination: {
                        dest
                            .background(CompatNavLinks(path: $path, prefix: prefix + 1))
                    },
                    label: { EmptyView() }
                )
                .opacity(0)
                .frame(width: 0, height: 0)
            } else {
                Color.clear.frame(width: 0, height: 0)
            }
        } else {
            Color.clear.frame(width: 0, height: 0)
        }
    }
}

public struct NavigationLinkCompat<Value: Hashable, Label: View>: View {
    let value: Value
    let label: Label
    @Environment(\.compatNavPath) private var navPath

    public var body: some View {
        Button {
            navPath?.wrappedValue.append(value)
        } label: { label }
    }
}

extension View {
    public func compatNavigationDestination<D: Hashable>(for data: D.Type, destination: @escaping (D) -> some View) -> some View {
        self.onAppear {
            CompatNavRegistry.shared.destinations[ObjectIdentifier(D.self)] = { any in
                AnyView(destination(any.base as! D))
            }
        }
    }

    public func compatNavigationDestination<D: View>(isPresented: Binding<Bool>, @ViewBuilder destination: () -> D) -> some View {
        self.background(
            NavigationLink(isActive: isPresented, destination: destination, label: { EmptyView() })
                .opacity(0)
                .frame(width: 0, height: 0)
        )
    }

    public func compatNavigationDestination<V: Hashable, D: View>(item: Binding<V?>, @ViewBuilder destination: @escaping (V) -> D) -> some View {
        self.background(
            NavigationLink(
                isActive: Binding(
                    get: { item.wrappedValue != nil },
                    set: { if !$0 { item.wrappedValue = nil } }
                ),
                destination: { if let v = item.wrappedValue { destination(v) } else { EmptyView() } },
                label: { EmptyView() }
            )
            .opacity(0)
            .frame(width: 0, height: 0)
        )
    }
}

// MARK: - alert (iOS 15+ new style) & confirmationDialog — overlay fallback with real buttons
struct CompatDialogHost<Actions: View, Message: View>: View {
    @Binding var isPresented: Bool
    let title: Text
    let showTitle: Bool
    @ViewBuilder let actions: () -> Actions
    @ViewBuilder let message: () -> Message

    var body: some View {
        if isPresented {
            ZStack {
                Color.black.opacity(0.35).ignoresSafeArea().onTapGesture { isPresented = false }
                VStack(spacing: 0) {
                    if showTitle {
                        title.font(.headline).foregroundColor(.primary)
                            .padding(.top, 18).padding(.horizontal, 16)
                    }
                    message()
                        .font(.subheadline).foregroundColor(.secondary)
                        .padding(.top, showTitle ? 8 : 18).padding(.horizontal, 16)
                    VStack(spacing: 0) {
                        actions()
                        Divider()
                        Button { isPresented = false } label: {
                            Text("Cancel").font(.body.weight(.semibold)).foregroundColor(.accentColor)
                                .frame(maxWidth: .infinity).padding(.vertical, 12)
                        }
                    }
                    .padding(.top, 14)
                }
                .frame(maxWidth: 300)
                .background(Color(UIColor.systemBackground))
                .cornerRadius(14)
                .padding(24)
            }
            .transition(.opacity)
            .animation(.easeInOut(duration: 0.15), value: isPresented)
        }
    }
}

extension View {
    @ViewBuilder
    public func compatAlert<A: View>(_ title: Text, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, @ViewBuilder actions: @escaping () -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: title, showTitle: titleVisibility != .hidden, actions: actions, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatAlert<A: View, M: View>(_ title: Text, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, @ViewBuilder actions: @escaping () -> A, @ViewBuilder message: @escaping () -> M) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: title, showTitle: titleVisibility != .hidden, actions: actions, message: message))
    }

    @ViewBuilder
    public func compatAlert<A: View, M: View>(_ titleKey: LocalizedStringKey, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, @ViewBuilder actions: @escaping () -> A, @ViewBuilder message: @escaping () -> M) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(titleKey), showTitle: titleVisibility != .hidden, actions: actions, message: message))
    }

    @ViewBuilder
    public func compatAlert<A: View, T>(_ title: Text, isPresented: Binding<Bool>, presenting data: T?, @ViewBuilder actions: @escaping (T) -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: title, showTitle: true, actions: { if let d = data { actions(d) } }, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatAlert<A: View, T>(_ titleKey: LocalizedStringKey, isPresented: Binding<Bool>, presenting data: T?, @ViewBuilder actions: @escaping (T) -> A) -> some View {



        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(titleKey), showTitle: true, actions: { if let d = data { actions(d) } }, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatAlert<A: View, T, M: View>(_ title: Text, isPresented: Binding<Bool>, presenting data: T?, @ViewBuilder actions: @escaping (T) -> A, @ViewBuilder message: @escaping () -> M) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: title, showTitle: true, actions: { if let d = data { actions(d) } }, message: message))
    }

    @ViewBuilder
    public func compatAlert<A: View, T, M: View>(_ titleKey: LocalizedStringKey, isPresented: Binding<Bool>, presenting data: T?, @ViewBuilder actions: @escaping (T) -> A, @ViewBuilder message: @escaping () -> M) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(titleKey), showTitle: true, actions: { if let d = data { actions(d) } }, message: message))
    }

    @ViewBuilder
    public func compatConfirmationDialog<A: View>(_ title: Text, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, @ViewBuilder actions: @escaping () -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: title, showTitle: titleVisibility != .hidden, actions: actions, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatConfirmationDialog<A: View>(_ titleKey: LocalizedStringKey, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, @ViewBuilder actions: @escaping () -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(titleKey), showTitle: titleVisibility != .hidden, actions: actions, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatConfirmationDialog<S: StringProtocol, A: View>(_ title: S, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, @ViewBuilder actions: @escaping () -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(String(title)), showTitle: titleVisibility != .hidden, actions: actions, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatConfirmationDialog<A: View, T>(_ title: Text, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, presenting data: T?, @ViewBuilder actions: @escaping (T) -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: title, showTitle: titleVisibility != .hidden, actions: { if let d = data { actions(d) } }, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatConfirmationDialog<A: View, T>(_ titleKey: LocalizedStringKey, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, presenting data: T?, @ViewBuilder actions: @escaping (T) -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(titleKey), showTitle: titleVisibility != .hidden, actions: { if let d = data { actions(d) } }, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatConfirmationDialog<A: View, M: View>(_ title: Text, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, @ViewBuilder actions: @escaping () -> A, @ViewBuilder message: @escaping () -> M) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: title, showTitle: titleVisibility != .hidden, actions: actions, message: message))
    }

    @ViewBuilder
    public func compatAlert<S: StringProtocol, A: View>(_ title: S, isPresented: Binding<Bool>, @ViewBuilder actions: @escaping () -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(String(title)), showTitle: true, actions: actions, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatAlert<S: StringProtocol, A: View, M: View>(_ title: S, isPresented: Binding<Bool>, @ViewBuilder actions: @escaping () -> A, @ViewBuilder message: @escaping () -> M) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(String(title)), showTitle: true, actions: actions, message: message))
    }
    @ViewBuilder
    public func compatConfirmationDialog<S: StringProtocol, A: View, M: View>(_ title: S, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, @ViewBuilder actions: @escaping () -> A, @ViewBuilder message: @escaping () -> M) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(String(title)), showTitle: titleVisibility != .hidden, actions: actions, message: message))
    }

    @ViewBuilder
    public func compatConfirmationDialog<S: StringProtocol, A: View, T>(_ title: S, isPresented: Binding<Bool>, titleVisibility: CompatVisibility = .automatic, presenting data: T?, @ViewBuilder actions: @escaping (T) -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(String(title)), showTitle: titleVisibility != .hidden, actions: { if let d = data { actions(d) } }, message: { EmptyView() }))
    }

    @ViewBuilder
    public func compatAlert<S: StringProtocol, A: View, T>(_ title: S, isPresented: Binding<Bool>, presenting data: T?, @ViewBuilder actions: @escaping (T) -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text(String(title)), showTitle: true, actions: { if let d = data { actions(d) } }, message: { EmptyView() }))
    }

}



// MARK: - compatAlert with error parameter
extension View {
    @ViewBuilder
    public func compatAlert<A: View, M: View, T: Error>(isPresented: Binding<Bool>, error: T?, @ViewBuilder actions: @escaping (T) -> A, @ViewBuilder message: @escaping (T) -> M) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text("Error"), showTitle: false, actions: { if let d = error { actions(d) } }, message: { if let d = error { message(d) } }))
    }
    @ViewBuilder
    public func compatAlert<A: View, T: Error>(isPresented: Binding<Bool>, error: T?, @ViewBuilder actions: @escaping (T) -> A) -> some View {
        self.overlay(CompatDialogHost(isPresented: isPresented, title: Text("Error"), showTitle: false, actions: { if let d = error { actions(d) } }, message: { EmptyView() }))
    }
}

// MARK: - bold/italic on non-Text views (iOS 16+ View variants)
extension View {
    public func bold() -> some View { self }
    public func italic() -> some View { self }
}

// MARK: - CompatSignposter (OSSignposter is iOS 15+) — no-op stand-in
public struct CompatSignposterState: @unchecked Sendable {}
public struct CompatSignposter: @unchecked Sendable {
    public init() {}
    public init(subsystem: String, category: String) {}
    public func makeSignpostID() -> Int { 0 }
    public func beginInterval(_ name: StaticString, id: Int) -> CompatSignposterState { CompatSignposterState() }
    public func endInterval(_ name: StaticString, _ state: CompatSignposterState) {}
}

// MARK: - dismiss (iOS 15+ environment)
public struct DismissAction {
    public func callAsFunction() {
        guard let cls = NSClassFromString("UIApplication") as? NSObject.Type,
              let app = cls.perform(NSSelectorFromString("sharedApplication"))?.takeUnretainedValue() as? NSObject,
              let sceneSet = app.perform(NSSelectorFromString("connectedScenes"))?.takeUnretainedValue() as? Set<NSObject> else { return }
        for scene in sceneSet {
            guard let window = scene.perform(NSSelectorFromString("keyWindow"))?.takeUnretainedValue() as? UIWindow else { continue }
            var top = window.rootViewController
            while let p = top?.presentedViewController { top = p }
            top?.dismiss(animated: true)
            return
        }
    }
}

extension EnvironmentValues {
    public var dismiss: DismissAction {
        get { DismissAction() }
        set {}
    }
}


// MARK: - Same-name shims for remaining iOS 15+ APIs (no rename needed)
extension View {
    // task(name:priority:file:line:_:) — iOS 15+
    public func task(name: String? = nil, priority: TaskPriority? = nil, file: StaticString = #file, line: UInt = #line, _ action: @escaping @Sendable () async -> Void) -> some View {
        self.onAppear { Task { await action() } }
    }

    // onSubmit(of:_:) — iOS 15+
    public func onSubmit(of triggers: CompatSubmitTriggers = .text, _ action: @escaping () -> Void) -> some View {
        self
    }

    // refreshable(action:) — iOS 15+
    public func refreshable(action: @escaping () async -> Void) -> some View {
        self
    }

    // swipeActions(edge:allowsFullSwipe:content:) — iOS 15+
    public func swipeActions<V: View>(edge: HorizontalEdge = .trailing, allowsFullSwipe: Bool = true, @ViewBuilder actions: () -> V) -> some View {
        self
    }

    // background(_:ignoresSafeAreaEdges:) — iOS 15+
    public func background<S: ShapeStyle>(_ style: S, ignoresSafeAreaEdges edges: Edge.Set = .all) -> some View {
        self
    }

    // controlGroupStyle — iOS 15+
    public func controlGroupStyle<S: ControlGroupStyle>(_ style: S) -> some View { self }

    // symbolRenderingMode — iOS 15+
    public func symbolRenderingMode(_ mode: SymbolRenderingMode?) -> some View { self }
}

// ControlGroupStyle protocol shim — iOS 15+
public protocol ControlGroupStyle: Sendable {}

// SymbolRenderingMode shim — iOS 15+
public struct SymbolRenderingMode: @unchecked Sendable {
    public static let monochrome = SymbolRenderingMode()
    public static let hierarchical = SymbolRenderingMode()
    public static let palette = SymbolRenderingMode()
    public static let multicolor = SymbolRenderingMode()
}

// Button role init — iOS 15+
extension Button where Label == Text {
    public init(role: CompatButtonRole?, action: @escaping () -> Void, @ViewBuilder label: () -> Text) {
        self.init(action: action, label: label)
    }
    public init(_ title: String, role: CompatButtonRole?, action: @escaping () -> Void) {
        self.init(title, action: action)
    }
    public init(_ titleKey: LocalizedStringKey, role: CompatButtonRole?, action: @escaping () -> Void) {
        self.init(titleKey, action: action)
    }
}

// CompatButtonRole — iOS 15+ ButtonRole
public enum CompatButtonRole: Sendable {
    case destructive
    case cancel
}

// Material bar — iOS 15+
extension ShapeStyle where Self == Color {
    public static var bar: Color { Color(UIColor.systemBackground) }
}

// FormatStyle / Date.FormatStyle — iOS 15+
extension Date {
    public func formatted(date: CompatDateFormatStyle, time: CompatTimeFormatStyle) -> String {
        let formatter = DateFormatter()
        switch date {
        case .numeric: formatter.dateStyle = .short
        case .abbreviated: formatter.dateStyle = .medium
        case .long: formatter.dateStyle = .long
        case .complete: formatter.dateStyle = .full
        }
        switch time {
        case .omitted: formatter.timeStyle = .none
        case .shortened: formatter.timeStyle = .short
        case .short: formatter.timeStyle = .short
        case .standard: formatter.timeStyle = .medium
        case .medium: formatter.timeStyle = .medium
        case .complete: formatter.timeStyle = .long
        }
        return formatter.string(from: self)
    }
}

// Number.formatted(.number.locale(...)) — iOS 15+
extension Int {
    public func formatted(_ style: CompatNumberStyle) -> String {
        let formatter = NumberFormatter()
        formatter.numberStyle = .decimal
        formatter.locale = Locale.current
        return formatter.string(from: NSNumber(value: self)) ?? String(self)
    }
}
extension Double {
    public func formatted(_ style: CompatNumberStyle) -> String {
        let formatter = NumberFormatter()
        formatter.numberStyle = .decimal
        formatter.locale = Locale.current
        return formatter.string(from: NSNumber(value: self)) ?? String(self)
    }
}

public struct CompatNumberStyle: Sendable {
    public static var number: CompatNumberStyle { CompatNumberStyle() }
    public func locale(_ locale: Locale) -> CompatNumberStyle { self }
}

// Section("...") { } — iOS 15+
extension Section where Parent == Text, Footer == EmptyView, Content: View {
    public init(_ titleKey: LocalizedStringKey, @ViewBuilder content: () -> Content) {
        self.init(header: Text(titleKey), content: content)
    }
    public init<S: StringProtocol>(_ title: S, @ViewBuilder content: () -> Content) {
        self.init(header: Text(title), content: content)
    }
}

// String.pointsOfInterest — iOS 15+
extension String {
    public static var pointsOfInterest: String { "pointsOfInterest" }
}

// ControlGroupStyle.navigation — iOS 15+
extension ControlGroupStyle where Self == CompatNavigationControlGroupStyle {
    public static var navigation: CompatNavigationControlGroupStyle { CompatNavigationControlGroupStyle() }
}
public struct CompatNavigationControlGroupStyle: ControlGroupStyle {}

// dynamicTypeSize subscript(dynamicMember:) — the shim already handles this




// MARK: - MEGA SHIM: All remaining iOS 15+ API shims

// Date.FormatStyle shim
extension Date {
    public struct FormatStyle {
        public init(date: CompatDateFormatStyle = .numeric, time: CompatTimeFormatStyle = .omitted, locale: Locale = .current) {}
        public init(date: CompatDateFormatStyle = .numeric, time: CompatTimeFormatStyle = .omitted) {}
    }
}

// Date.formatted(_ style:) shim
extension Date {
    public func formatted(_ style: FormatStyle) -> String {
        let formatter = DateFormatter()
        formatter.dateStyle = .medium
        formatter.timeStyle = .none
        return formatter.string(from: self)
    }
    public func formatted() -> String {
        let formatter = DateFormatter()
        formatter.dateStyle = .medium
        formatter.timeStyle = .short
        return formatter.string(from: self)
    }
}

// Date.formatted(.relative(...)) shim
extension Date {
    public func formatted(_ style: CompatRelativeFormatStyle) -> String {
        let formatter = RelativeDateTimeFormatter()
        formatter.unitsStyle = .full
        return formatter.localizedString(for: self, relativeTo: Date())
    }
}
public struct CompatRelativeFormatStyle {
    public static func relative(presentation: CompatRelativePresentation = .numeric, unitsStyle: CompatRelativeUnitsStyle = .wide) -> CompatRelativeFormatStyle { CompatRelativeFormatStyle() }
}
public enum CompatRelativePresentation { case numeric, named, abbreviated }
public enum CompatRelativeUnitsStyle { case wide, abbreviated, narrow, spellOut, ordinal }

// Button(role:action:label:) shim
extension Button where Label == Text {
    public init(role: CompatButtonRole?, action: @escaping () -> Void, @ViewBuilder label: () -> Text) {
        self.init(action: action, label: label)
    }
    public init(_ title: String, role: CompatButtonRole?, action: @escaping () -> Void) {
        self.init(title, action: action)
    }
    public init(_ titleKey: LocalizedStringKey, role: CompatButtonRole?, action: @escaping () -> Void) {
        self.init(titleKey, action: action)
    }
}

// TextField(text:prompt:label:) shim
extension TextField where Label == Text {
    public init(text: Binding<String>, prompt: Text?, label: @escaping () -> Text) {
        self.init("", text: text)
    }
    public init(text: Binding<String>, prompt: Text?) {
        self.init("", text: text)
    }
    public init(_ titleKey: LocalizedStringKey, text: Binding<String>, prompt: Text?) {
        self.init(titleKey, text: text)
    }
}

// background(_:in:fillStyle:) shim
extension View {
    public func background<S: ShapeStyle, T: Shape>(_ style: S, in shape: T, fillStyle: FillStyle = FillStyle()) -> some View {
        self.background(shape.fill(style))
    }
}

// FillStyle shim
public struct FillStyle {
    public init(eoFill: Bool = false, antialiased: Bool = true) {}
    public init(eoFill: Bool, antialiased: Bool) { }
    public init() {}
}

// tint on ShapeStyle (HierarchicalShapeStyle) — iOS 15+
extension ShapeStyle where Self == HierarchicalShapeStyle {
    public static var tint: HierarchicalShapeStyle { HierarchicalShapeStyle.primary }
    public static var secondary: HierarchicalShapeStyle { HierarchicalShapeStyle.secondary }
    public static var primary: HierarchicalShapeStyle { HierarchicalShapeStyle.primary }
    public static var tertiary: HierarchicalShapeStyle { HierarchicalShapeStyle.tertiary }
    public static var quaternary: HierarchicalShapeStyle { HierarchicalShapeStyle.quaternary }
}

// HierarchicalShapeStyle shim
public struct HierarchicalShapeStyle {
    public static let primary = HierarchicalShapeStyle()
    public static let secondary = HierarchicalShapeStyle()
    public static let tertiary = HierarchicalShapeStyle()
    public static let quaternary = HierarchicalShapeStyle()
    public func opacity(_ opacity: Double) -> HierarchicalShapeStyle { self }
}

// Color.secondary shim — same-name, same-module wins
extension Color {
    public static var secondary: Color { Color(UIColor.secondaryLabel) }
    public static var tertiary: Color { Color(UIColor.tertiaryLabel) }
    public static var quaternary: Color { Color(UIColor.quaternaryLabel) }
}

// textInputAutocapitalization shim
extension View {
    public func textInputAutocapitalization(_ autocapitalization: CompatTextInputAutocapitalization?) -> some View { self }
}
public struct CompatTextInputAutocapitalization {
    public static let never = CompatTextInputAutocapitalization()
    public static let words = CompatTextInputAutocapitalization()
    public static let sentences = CompatTextInputAutocapitalization()
    public static let characters = CompatTextInputAutocapitalization()
}

// submitLabel shim
extension View {
    public func submitLabel(_ label: CompatSubmitLabel) -> some View { self }
}
public struct CompatSubmitLabel {
    public static let done = CompatSubmitLabel()
    public static let go = CompatSubmitLabel()
    public static let send = CompatSubmitLabel()
    public static let join = CompatSubmitLabel()
    public static let route = CompatSubmitLabel()
    public static let search = CompatSubmitLabel()
    public static let `return` = CompatSubmitLabel()
    public static let next = CompatSubmitLabel()
    public static let `continue` = CompatSubmitLabel()
}

#endif

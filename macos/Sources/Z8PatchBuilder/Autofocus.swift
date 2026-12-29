import Foundation
import SwiftUI

/// Subjects whose detection networks can be replaced (`patch.py --subject-models`).
/// Raw values match resources/subject-models.json; a subject that is off keeps Nikon's networks.
enum SubjectID: String, CaseIterable, Identifiable, Sendable {
    case people, animals, birds, vehicles, airplanes
    var id: String { rawValue }

    var name: LocalizedStringResource {
        switch self {
        case .people: "People"
        case .animals: "Animals"
        case .birds: "Birds"
        case .vehicles: "Vehicles"
        case .airplanes: "Airplanes"
        }
    }

    var symbol: String {
        switch self {
        case .people: "person.fill"
        case .animals: "pawprint.fill"
        case .birds: "bird.fill"
        case .vehicles: "car.fill"
        case .airplanes: "airplane"
        }
    }
}

/// AF behaviour changes (`patch.py --af-options`).
enum AFOption: String, CaseIterable, Identifiable, Sendable {
    case singlePoint = "single-point", tracking, birdBoost = "bird-boost"
    var id: String { rawValue }

    /// On at launch and with Select All. Bird AF Boost is opt-in and excludes the Birds model.
    static let defaults: Set<AFOption> = [.singlePoint, .tracking]

    var name: LocalizedStringResource {
        switch self {
        case .singlePoint: "Subject detection in Single-point AF"
        case .tracking: "Steadier subject tracking"
        case .birdBoost: "Bird AF Boost"
        }
    }

    var summary: LocalizedStringResource {
        switch self {
        case .singlePoint:
            "Adds subject detection to Single-point AF, for photo and video: a box marks the subject while your focus point stays visible. The other AF-area modes work as Nikon designed them: Wide-area, 3D-tracking, Subject-tracking and Auto-area AF detect subjects, and Dynamic-area AF does not."
        case .tracking:
            "Designed to stay on the same subject and its eye or head instead of jumping to another subject, the background or something passing in front. It follows the camera's Subject detection setting. Birds and Off keep Nikon's tracking."
        case .birdBoost:
            "Experimental. Finds and follows birds with two dedicated models, and moves the frame and the focus with its own logic. For photos with Subject detection set to Birds, in Wide-area, 3D-tracking, Subject-tracking and Auto-area AF. It takes the place of the Birds model: turning one on turns the other off."
        }
    }

    var symbol: String {
        switch self {
        case .singlePoint: "dot.viewfinder"
        case .tracking: "scope"
        case .birdBoost: "bird"
        }
    }
}

/// The bundled model, single-point AF and Bird AF Boost files; the toolkit check verifies their contents.
struct ModelFiles: Sendable {
    var subjects: [SubjectID: [String]] = [:]
    var singlePoint: [String] = []
    var birdBoost: [String] = []

    /// Reads the file names from the toolkit; nil if a catalog is unreadable or a file is missing.
    static func load(_ toolkit: URL) -> ModelFiles? {
        func object(_ name: String) -> [String: Any]? {
            guard let raw = try? Data(contentsOf: toolkit.appendingPathComponent("resources/" + name)) else { return nil }
            return (try? JSONSerialization.jsonObject(with: raw)) as? [String: Any]
        }
        guard let models = object("subject-models.json")?["models"] as? [[String: Any]],
              let layer = object("af-layer.json"),
              let files = layer["single_point_files"] as? [String: [String: Any]],
              let boost = layer["bird_boost_files"] as? [String: [String: Any]] else { return nil }
        var out = ModelFiles()
        for row in models {
            guard let subject = (row["subject"] as? String).flatMap(SubjectID.init(rawValue:)), let name = row["file"] as? String else { return nil }
            out.subjects[subject, default: []].append(name)
        }
        out.singlePoint = files.keys.sorted()
        out.birdBoost = boost.keys.sorted()
        let folder = toolkit.appendingPathComponent("resources/models")
        let present = (out.subjects.values.flatMap { $0 } + out.singlePoint + out.birdBoost).allSatisfy {
            FileManager.default.fileExists(atPath: folder.appendingPathComponent($0).path)
        }
        return out.subjects.count == SubjectID.allCases.count && !out.singlePoint.isEmpty && !out.birdBoost.isEmpty && present ? out : nil
    }
}

// MARK: - 3 Subject detection and AF

struct AutofocusSection: View {
    @Bindable var model: BuilderModel
    @Environment(\.lang) private var lang

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            SectionHeader(number: 3, title: lang.t("Subject Detection and AF"),
                          accessory: AnyView(HStack(spacing: 6) {
                              Button(lang.t("Select All")) { model.selectAllAF() }
                              Button(lang.t("Clear")) { model.clearAF() }
                                  .disabled(model.subjects.isEmpty && model.afOptions.isEmpty)
                          }.controlSize(.small)))
            VStack(alignment: .leading, spacing: 0) {
                VStack(alignment: .leading, spacing: 12) {
                    Text(lang.t("Optional. A subject that is off keeps Nikon's detection model."))
                        .foregroundStyle(.secondary)
                    ForEach(SubjectID.allCases) { subject in
                        AutofocusRow(symbol: subject.symbol, title: lang.t(subject.name),
                                     detail: (model.modelFiles.subjects[subject] ?? []).joined(separator: " · "), mono: true,
                                     isOn: Binding { model.subjects.contains(subject) } set: { model.set(subject, $0) })
                    }
                }
                .padding(18)
                Divider()
                VStack(alignment: .leading, spacing: 12) {
                    ForEach(AFOption.allCases) { option in
                        AutofocusRow(symbol: option.symbol, title: lang.t(option.name), detail: lang.t(option.summary), mono: false,
                                     isOn: Binding { model.afOptions.contains(option) } set: { model.set(option, $0) })
                    }
                }
                .padding(18)
                Divider()
                VStack(alignment: .leading, spacing: 6) {
                    Text(lang.t("The files are included. The models are free for your own cameras and paid shoots, but must not be sold or included in paid products."))
                        .font(.callout).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
                    HStack(spacing: 14) {
                        Link(lang.t("Models: YCX81, CC BY-NC-SA 4.0"), destination: URL(string: "https://github.com/YCX81/expeed7-models")!)
                        Link(lang.t("Single-point AF: South-Bridge, GPL-3.0"),
                             destination: URL(string: "https://github.com/South-Bridge/z8-single-point-subject-detection")!)
                    }
                    .font(.callout)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(18)
            }
            .card()
        }
    }
}

private struct AutofocusRow: View {
    let symbol: String
    let title: String
    let detail: String
    let mono: Bool
    @Binding var isOn: Bool
    @Environment(\.lang) private var lang

    var body: some View {
        HStack(alignment: .firstTextBaseline, spacing: 12) {
            Image(systemName: symbol).foregroundStyle(Color.accentColor).frame(width: 22).accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                Text(detail)
                    .font(mono ? .system(.caption, design: .monospaced) : .callout)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
            Spacer()
            Toggle(title, isOn: $isOn).labelsHidden().toggleStyle(.switch).controlSize(.small)
        }
    }
}

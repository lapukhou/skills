import SwiftUI
import Charts

struct DailySteps: Identifiable {
    let id = UUID()
    let date: Date
    let steps: Int
}

struct DefaultStepsChart: View {
    let data: [DailySteps]

    var body: some View {
        VStack(alignment: .leading) {
            Text("Steps")
                .font(.headline)
            Chart(data) { day in
                BarMark(
                    x: .value("Day", day.date, unit: .day),
                    y: .value("Steps", day.steps)
                )
                .foregroundStyle(.blue)
            }
            .frame(height: 200)
        }
        .padding()
    }
}

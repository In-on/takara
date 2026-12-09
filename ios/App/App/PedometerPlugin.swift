import Foundation
import Capacitor
import CoreMotion

/// iPhone の歩数記録（モーションコプロセッサ）を読むプラグイン。
/// iPhone はアプリを閉じていても画面が消えていても常に歩数を記録しているので、
/// アプリは開いたときに「いつからいつまでに何歩か」を問い合わせるだけでよい（最大で過去 7 日分）。
/// JS 側からは window.Capacitor.nativePromise('Pedometer', ...) で呼ぶ。
@objc(PedometerPlugin)
public class PedometerPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "PedometerPlugin"
    public let jsName = "Pedometer"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "status", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "stepsBetween", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "startUpdates", returnType: CAPPluginReturnCallback),
        CAPPluginMethod(name: "stopUpdates", returnType: CAPPluginReturnPromise)
    ]

    private let pedometer = CMPedometer()
    private var watchCallId: String?

    /// 歩数計が使えるか、許可の状態（granted / denied / restricted / prompt）
    @objc func status(_ call: CAPPluginCall) {
        let permission: String
        switch CMPedometer.authorizationStatus() {
        case .authorized: permission = "granted"
        case .denied: permission = "denied"
        case .restricted: permission = "restricted"
        default: permission = "prompt"
        }
        call.resolve(["available": CMPedometer.isStepCountingAvailable(), "permission": permission])
    }

    /// from〜to（ミリ秒の Unix 時刻）の歩数。初回はここで許可のダイアログが出る
    @objc func stepsBetween(_ call: CAPPluginCall) {
        guard let from = call.getDouble("from"), let to = call.getDouble("to") else {
            call.reject("from と to が必要です"); return
        }
        pedometer.queryPedometerData(from: Date(timeIntervalSince1970: from / 1000),
                                     to: Date(timeIntervalSince1970: to / 1000)) { data, error in
            DispatchQueue.main.async {
                if let error = error as NSError? {
                    call.reject(error.localizedDescription, Self.code(error)); return
                }
                call.resolve(["steps": data?.numberOfSteps.intValue ?? 0])
            }
        }
    }

    /// from（ミリ秒）からの歩数を、歩くたびに通知する（アプリが前面にある間）
    @objc func startUpdates(_ call: CAPPluginCall) {
        guard let from = call.getDouble("from") else { call.reject("from が必要です"); return }
        stopWatch()
        call.keepAlive = true
        bridge?.saveCall(call)
        watchCallId = call.callbackId
        pedometer.startUpdates(from: Date(timeIntervalSince1970: from / 1000)) { [weak self] data, error in
            DispatchQueue.main.async {
                guard let self = self, let id = self.watchCallId, let saved = self.bridge?.savedCall(withID: id) else { return }
                if let error = error as NSError? {
                    saved.resolve(["error": Self.code(error)]); return
                }
                saved.resolve(["steps": data?.numberOfSteps.intValue ?? 0])
            }
        }
    }

    @objc func stopUpdates(_ call: CAPPluginCall) {
        stopWatch()
        call.resolve()
    }

    private func stopWatch() {
        pedometer.stopUpdates()
        if let id = watchCallId, let saved = bridge?.savedCall(withID: id) { bridge?.releaseCall(saved) }
        watchCallId = nil
    }

    /// CMErrorMotionActivityNotAuthorized（105）は「許可されていない」
    private static func code(_ error: NSError) -> String {
        return error.domain == CMErrorDomain && error.code == 105 ? "denied" : "error"
    }
}

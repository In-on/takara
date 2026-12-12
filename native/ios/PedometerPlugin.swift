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
        CAPPluginMethod(name: "stopUpdates", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "clock", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "serverTime", returnType: CAPPluginReturnPromise)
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

    /// ずる対策：時計を書きかえても変わらない時間。
    /// mono = 起動してからの経過ミリ秒（スリープ中も進む。時計の変更に影響されない）、boot = 起動ごとに変わる ID
    @objc func clock(_ call: CAPPluginCall) {
        let mono = Double(clock_gettime_nsec_np(CLOCK_MONOTONIC_RAW)) / 1_000_000
        var size = 0
        sysctlbyname("kern.bootsessionuuid", nil, &size, nil, 0)
        var buf = [CChar](repeating: 0, count: max(size, 1))
        sysctlbyname("kern.bootsessionuuid", &buf, &size, nil, 0)
        call.resolve(["mono": mono, "boot": String(cString: buf)])
    }

    /// ずる対策：ネットの時刻（サーバーが返す Date）をミリ秒の Unix 時刻で返す。オフラインなら reject
    @objc func serverTime(_ call: CAPPluginCall) {
        var req = URLRequest(url: URL(string: "https://in-on.github.io/takara/manifest.webmanifest")!,
                             cachePolicy: .reloadIgnoringLocalAndRemoteCacheData, timeoutInterval: 6)
        req.httpMethod = "HEAD"
        URLSession.shared.dataTask(with: req) { _, resp, err in
            DispatchQueue.main.async {
                guard err == nil, let h = (resp as? HTTPURLResponse)?.value(forHTTPHeaderField: "Date") else {
                    call.reject("offline"); return
                }
                let f = DateFormatter()
                f.locale = Locale(identifier: "en_US_POSIX"); f.timeZone = TimeZone(identifier: "GMT")
                f.dateFormat = "EEE, dd MMM yyyy HH:mm:ss zzz"
                guard let d = f.date(from: h) else { call.reject("bad date"); return }
                call.resolve(["t": d.timeIntervalSince1970 * 1000])
            }
        }.resume()
    }

    /// CMErrorMotionActivityNotAuthorized（105）は「許可されていない」
    private static func code(_ error: NSError) -> String {
        return error.domain == CMErrorDomain && error.code == 105 ? "denied" : "error"
    }
}

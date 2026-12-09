import UIKit
import Capacitor

/// アプリ内のプラグイン（PedometerPlugin）を登録するための画面。
/// Main.storyboard の最初の画面のクラスをこれにしてある（scripts/setup-ios.mjs）。
class MainViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(PedometerPlugin())
    }
}

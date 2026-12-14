import Foundation
import Capacitor
import StoreKit

/// App 内課金（StoreKit 2）。広告パスのような「一度買えばずっと使える」商品（非消耗型）を扱う。
/// JS 側からは window.Capacitor.nativePromise('Store', ...) で呼ぶ。
///   products({ids})  … 商品の値段（その国の表示。例「¥480」）
///   buy({id})        … 購入画面を出す。{ result: 'ok' | 'cancelled' | 'pending' }
///   owned({ids})     … 今持っている商品（返金されたものは入らない）{ ids: [...] }
///   restore({ids})   … App Store と同期してから owned と同じものを返す（「購入を復元」ボタン用）
@objc(StorePlugin)
public class StorePlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "StorePlugin"
    public let jsName = "Store"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "products", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "buy", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "owned", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "restore", returnType: CAPPluginReturnPromise)
    ]

    private var updates: Task<Void, Never>?

    override public func load() {
        // アプリの外で済んだ購入（承認待ちだった購入、別の端末での購入など）を受け取って完了させる
        updates = Task.detached {
            for await result in Transaction.updates {
                if case .verified(let t) = result { await t.finish() }
            }
        }
    }

    deinit { updates?.cancel() }

    @objc func products(_ call: CAPPluginCall) {
        let ids = call.getArray("ids", String.self) ?? []
        Task {
            do {
                let list = try await Product.products(for: ids)
                var out: [String: Any] = [:]
                for p in list { out[p.id] = ["price": p.displayPrice, "name": p.displayName] }
                call.resolve(["products": out])
            } catch {
                call.reject(error.localizedDescription, "products_failed")
            }
        }
    }

    @objc func buy(_ call: CAPPluginCall) {
        guard let id = call.getString("id") else { call.reject("id がありません", "bad_id"); return }
        Task {
            do {
                guard let product = try await Product.products(for: [id]).first else {
                    call.reject("商品が見つかりません", "not_found"); return
                }
                switch try await product.purchase() {
                case .success(let result):
                    guard case .verified(let t) = result else {
                        call.reject("購入を確かめられませんでした", "unverified"); return
                    }
                    await t.finish()
                    call.resolve(["result": "ok"])
                case .userCancelled:
                    call.resolve(["result": "cancelled"])
                case .pending:
                    call.resolve(["result": "pending"])   // 保護者の承認待ちなど。済んだら Transaction.updates に来る
                @unknown default:
                    call.resolve(["result": "cancelled"])
                }
            } catch {
                call.reject(error.localizedDescription, "buy_failed")
            }
        }
    }

    @objc func owned(_ call: CAPPluginCall) {
        let ids = Set(call.getArray("ids", String.self) ?? [])
        Task { call.resolve(["ids": await Self.currentlyOwned(ids)]) }
    }

    @objc func restore(_ call: CAPPluginCall) {
        let ids = Set(call.getArray("ids", String.self) ?? [])
        Task {
            do { try await AppStore.sync() } catch {
                // サインインを取り消したときなど。持っている分はそのまま返す
            }
            call.resolve(["ids": await Self.currentlyOwned(ids)])
        }
    }

    private static func currentlyOwned(_ ids: Set<String>) async -> [String] {
        var out: [String] = []
        for await result in Transaction.currentEntitlements {
            if case .verified(let t) = result, t.revocationDate == nil, ids.isEmpty || ids.contains(t.productID) {
                out.append(t.productID)
            }
        }
        return out
    }
}

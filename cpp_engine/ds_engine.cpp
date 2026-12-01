#include <iostream>
#include <string>
#include <vector>
#include <queue>
#include <unordered_map>
#include <algorithm>

using namespace std;

// هيكل يمثل كيس الدم
struct BloodUnit {
    int unit_id;
    string blood_type;
    string expiry_date; // صيغة YYYY-MM-DD تترتب زمنياً تلقائياً

    // معامل المقارنة لبناء Min-Heap (أقرب تاريخ انتهاء في الأعلى)
    bool operator>(const BloodUnit& other) const {
        return expiry_date > other.expiry_date;
    }
};

// دالة إرجاع خريطة توافق الفصائل (المُستقبِل -> الفصائل المتبرعة المتوافقة معه)
unordered_map<string, vector<string>> getCompatibilityMap() {
    return {
        {"O-",  {"O-"}},
        {"O+",  {"O+", "O-"}},
        {"A-",  {"A-", "O-"}},
        {"A+",  {"A+", "A-", "O+", "O-"}},
        {"B-",  {"B-", "O-"}},
        {"B+",  {"B+", "B-", "O+", "O-"}},
        {"AB-", {"AB-", "A-", "B-", "O-"}},
        {"AB+", {"AB+", "AB-", "A+", "A-", "B+", "B-", "O+", "O-"}} // مستقبل عام
    };
}

int main() {
    string requested_type;
    int n;

    // قراءة الفصيلة المطلوبة وعدد الأكياس المتاحة من بايثون
    if (!(cin >> requested_type >> n)) {
        return 1;
    }

    auto compat_map = getCompatibilityMap();
    if (compat_map.find(requested_type) == compat_map.end()) {
        cout << "NONE\n";
        return 0;
    }

    const vector<string>& allowed = compat_map[requested_type];

    // Min-Heap لاختيار الكيس الأقرب للانتهاء أولاً
    priority_queue<BloodUnit, vector<BloodUnit>, greater<BloodUnit>> min_heap;

    for (int i = 0; i < n; i++) {
        BloodUnit u;
        cin >> u.unit_id >> u.blood_type >> u.expiry_date;

        // إضافة الكيس للـ Min-Heap فقط إذا كانت فصيلته متوافقة مع المطلوب
        if (find(allowed.begin(), allowed.end(), u.blood_type) != allowed.end()) {
            min_heap.push(u);
        }
    }

    if (min_heap.empty()) {
        cout << "NONE\n";
    } else {
        BloodUnit best = min_heap.top();
        cout << best.unit_id << "|" << best.blood_type << "|" << best.expiry_date << "\n";
    }

    return 0;
}
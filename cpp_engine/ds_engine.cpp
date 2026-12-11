#include <iostream>
#include <string>
#include <vector>
#include <queue>
#include <unordered_map>
#include <algorithm>

using namespace std;

// Struct representing a blood unit
struct BloodUnit {
    int unit_id;
    string blood_type;
    string expiry_date; // YYYY-MM-DD format sorts chronologically automatically

// Comparator to build a Min-Heap (earliest expiry date at the top)
    bool operator>(const BloodUnit& other) const {
        return expiry_date > other.expiry_date;
    }
};

// Function returning the blood type compatibility map (recipient -> compatible donor types)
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

// Read the requested blood type and the number of available units from Python
    if (!(cin >> requested_type >> n)) {
        return 1;
    }

    auto compat_map = getCompatibilityMap();
    if (compat_map.find(requested_type) == compat_map.end()) {
        cout << "NONE\n";
        return 0;
    }

    const vector<string>& allowed = compat_map[requested_type];

// Min-Heap to select the unit closest to expiration first
    priority_queue<BloodUnit, vector<BloodUnit>, greater<BloodUnit>> min_heap;

    for (int i = 0; i < n; i++) {
        BloodUnit u;
        cin >> u.unit_id >> u.blood_type >> u.expiry_date;

// Add the unit to the Min-Heap only if its blood type is compatible with the request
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
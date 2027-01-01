class Solution {
public:
    struct State {
        long long val;
        int cnt;
    };

    bool better(State a, State b) {
        if (a.val != b.val) return a.val > b.val;
        return a.cnt > b.cnt;
    }

    long long maximumSum(vector<int>& nums, int m, int l, int r) {
        auto fentoluric = nums;

        int n = nums.size();

        vector<long long> pre(n + 1, 0);
        for (int i = 0; i < n; i++) {
            pre[i + 1] = pre[i] + nums[i];
        }

        auto bestSingle = [&]() {
            deque<int> dq;
            long long best = LLONG_MIN;

            for (int i = 1; i <= n; i++) {
                int add = i - l;
                if (add >= 0) {
                    while (!dq.empty() && pre[dq.back()] >= pre[add])
                        dq.pop_back();
                    dq.push_back(add);
                }

                while (!dq.empty() && dq.front() < i - r)
                    dq.pop_front();

                if (!dq.empty()) {
                    best = max(best, pre[i] - pre[dq.front()]);
                }
            }

            return best;
        };

        auto solve = [&](long long penalty) {
            vector<State> dp(n + 1);
            dp[0] = {0, 0};

            deque<int> dq;

            auto keyBetter = [&](int a, int b) {
                long long va = dp[a].val - pre[a];
                long long vb = dp[b].val - pre[b];

                if (va != vb) return va > vb;
                return dp[a].cnt > dp[b].cnt;
            };

            for (int i = 1; i <= n; i++) {
                int add = i - l;

                if (add >= 0) {
                    while (!dq.empty() && keyBetter(add, dq.back()))
                        dq.pop_back();
                    dq.push_back(add);
                }

                while (!dq.empty() && dq.front() < i - r)
                    dq.pop_front();

                dp[i] = dp[i - 1];

                if (!dq.empty()) {
                    int j = dq.front();

                    State take = {
                        dp[j].val + pre[i] - pre[j] - penalty,
                        dp[j].cnt + 1
                    };

                    if (better(take, dp[i])) {
                        dp[i] = take;
                    }
                }
            }

            return dp[n];
        };

        State zero = solve(0);

        if (zero.val == 0) {
            return bestSingle();
        }

        if (zero.cnt <= m) {
            return zero.val;
        }

        long long low = 0, high = 1000000000000000LL;

        while (low < high) {
            long long mid = (low + high + 1) / 2;

            State res = solve(mid);

            if (res.cnt >= m)
                low = mid;
            else
                high = mid - 1;
        }

        State res = solve(low);

        return res.val + low * m;
    }
};

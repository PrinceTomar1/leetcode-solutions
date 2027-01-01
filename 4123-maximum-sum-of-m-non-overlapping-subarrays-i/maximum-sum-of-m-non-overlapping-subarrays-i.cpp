class Solution {
public:
    long long maximumSum(vector<int>& nums, int m, int l, int r) {
        int n = nums.size();

        vector<long long> pre(n + 1, 0);
        for (int i = 0; i < n; i++)
            pre[i + 1] = pre[i] + nums[i];

        const long long NEG = -(long long)4e18;

        vector<long long> dpPrev(n + 1, NEG), dpCur(n + 1, NEG);

        for (int i = 0; i <= n; i++)
            dpPrev[i] = 0;

        long long ans = NEG;

        for (int take = 1; take <= m; take++) {

            fill(dpCur.begin(), dpCur.end(), NEG);

            multiset<long long> best;

            int addPtr = 0;

            for (int i = 1; i <= n; i++) {

                dpCur[i] = dpCur[i - 1];

                while (addPtr <= i - l) {
                    if (dpPrev[addPtr] != NEG)
                        best.insert(dpPrev[addPtr] - pre[addPtr]);
                    addPtr++;
                }

                int removePos = i - r - 1;

                if (removePos >= 0) {
                    auto it = best.find(dpPrev[removePos] - pre[removePos]);
                    if (it != best.end())
                        best.erase(it);
                }

                if (!best.empty()) {
                    dpCur[i] = max(
                        dpCur[i],
                        pre[i] + *best.rbegin()
                    );
                }

                ans = max(ans, dpCur[i]);
            }

            swap(dpPrev, dpCur);
        }

        return ans;
    }
};

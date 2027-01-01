class Solution {
public:
    vector<vector<int>> ans;

    void solve(vector<int>& nums, int target, int start,
               vector<int>& current) {

        if (target == 0) {
            ans.push_back(current);
            return;
        }

        for (int i = start; i < nums.size(); i++) {

            if (i > start && nums[i] == nums[i - 1])
                continue;

            if (nums[i] > target)
                break;

            current.push_back(nums[i]);

            solve(nums, target - nums[i], i + 1, current);

            current.pop_back();
        }
    }

    vector<vector<int>> combinationSum2(vector<int>& candidates,
                                        int target) {
        sort(candidates.begin(), candidates.end());

        vector<int> current;
        solve(candidates, target, 0, current);

        return ans;
    }
};

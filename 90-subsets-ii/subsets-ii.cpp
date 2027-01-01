class Solution {
public:
    vector<vector<int>> ans;

    void solve(vector<int>& nums, int start,
               vector<int>& current) {

        ans.push_back(current);

        for (int i = start; i < nums.size(); i++) {

            // Skip repeated numbers at the same level
            if (i > start && nums[i] == nums[i - 1])
                continue;

            current.push_back(nums[i]);

            solve(nums, i + 1, current);

            current.pop_back();
        }
    }

    vector<vector<int>> subsetsWithDup(vector<int>& nums) {
        sort(nums.begin(), nums.end());

        vector<int> current;
        solve(nums, 0, current);

        return ans;
    }
};

class Solution {
public:
    vector<vector<int>> ans;

    void makeSubsets(vector<int>& nums, int index,
                     vector<int>& current) {

        if (index == nums.size()) {
            ans.push_back(current);
            return;
        }

        // Do not take the current number
        makeSubsets(nums, index + 1, current);

        // Take the current number
        current.push_back(nums[index]);

        makeSubsets(nums, index + 1, current);

        // Remove it before going back
        current.pop_back();
    }

    vector<vector<int>> subsets(vector<int>& nums) {
        vector<int> current;
        makeSubsets(nums, 0, current);
        return ans;
    }
};
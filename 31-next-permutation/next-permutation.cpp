class Solution {
public:
    void nextPermutation(vector<int>& nums) {
        int i = nums.size() - 2;

        // Find the first number smaller than its next number
        while (i >= 0 && nums[i] >= nums[i + 1]) {
            i--;
        }

        // Find a number just bigger than nums[i]
        if (i >= 0) {
            int j = nums.size() - 1;

            while (nums[j] <= nums[i]) {
                j--;
            }

            swap(nums[i], nums[j]);
        }

        // Reverse the remaining part
        reverse(nums.begin() + i + 1, nums.end());
    }
};

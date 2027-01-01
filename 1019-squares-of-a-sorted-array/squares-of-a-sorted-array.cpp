class Solution {
public:
    vector<int> sortedSquares(vector<int>& nums) {
        vector<int> ans(nums.size());

        int left = 0;
        int right = nums.size() - 1;
        int index = nums.size() - 1;

        while (left <= right) {
            int a = nums[left] * nums[left];
            int b = nums[right] * nums[right];

            if (a > b) {
                ans[index--] = a;
                left++;
            } else {
                ans[index--] = b;
                right--;
            }
        }

        return ans;
    }
};

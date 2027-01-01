class Solution {
public:

    int longestConsecutive(vector<int>& nums) {

        int n = nums.size();

        if(n == 0)
            return 0;

        unordered_set<int> st;

        // Insert all elements into set
        for(int i = 0; i < n; i++) {
            st.insert(nums[i]);
        }

        int longest = 1;

        // Traverse set
        for(auto it : st) {

            // Check starting element
            if(st.find(it - 1) == st.end()) {

                int count = 1;
                int x = it;

                // Count consecutive numbers
                while(st.find(x + 1) != st.end()) {
                    x = x + 1;
                    count = count + 1;
                }

                longest = max(longest, count);
            }
        }

        return longest;
    }
};

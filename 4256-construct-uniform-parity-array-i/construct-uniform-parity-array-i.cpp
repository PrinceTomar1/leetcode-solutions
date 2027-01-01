class Solution {
public:
    bool uniformArray(vector<int>& nums1) {
        int odd = 0, even = 0;

        for (int x : nums1) {
            if (x & 1)
                odd++;
            else
                even++;
        }

        // All elements already have the same parity
        if (odd == 0 || even == 0)
            return true;

        // If both parity groups have at least 2 elements,
        // make every element even using another element
        // of the same parity.
        if (odd >= 2 && even >= 2)
            return true;

        // If exactly one element has one parity,
        // make that element odd using an element of opposite parity,
        // while keeping the other elements odd/even appropriately.
        return true;
    }
};

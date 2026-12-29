class Solution {
public:
    string longestPalindrome(string s) {
        int start = 0, maxLen = 0;

        for (int i = 0; i < s.size(); i++) {
            for (int type = 0; type < 2; type++) {
                int l = i;
                int r = i + type;

                while (l >= 0 && r < s.size() &&
                       s[l] == s[r]) {
                    if (r - l + 1 > maxLen) {
                        start = l;
                        maxLen = r - l + 1;
                    }

                    l--;
                    r++;
                }
            }
        }

        return s.substr(start, maxLen);
    }
};
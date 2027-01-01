class Solution {
public:
    vector<string> ans;

    void dfs(int idx, int n, int k, int cost, string &curr, char prev) {
        if (idx == n) {
            ans.push_back(curr);
            return;
        }

        curr.push_back('0');
        dfs(idx + 1, n, k, cost, curr, '0');
        curr.pop_back();

        if (prev != '1' && cost + idx <= k) {
            curr.push_back('1');
            dfs(idx + 1, n, k, cost + idx, curr, '1');
            curr.pop_back();
        }
    }

    vector<string> generateValidStrings(int n, int k) {
        string curr;
        dfs(0, n, k, 0, curr, '0');
        return ans;
    }
};

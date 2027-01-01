class Solution {
public:
    int largestRectangle(vector<int>& heights) {
        stack<int> st;
        int answer = 0;

        for (int i = 0; i <= heights.size(); i++) {
            int current = (i == heights.size()) ? 0 : heights[i];

            while (!st.empty() && heights[st.top()] > current) {
                int height = heights[st.top()];
                st.pop();

                int width;

                if (st.empty())
                    width = i;
                else
                    width = i - st.top() - 1;

                answer = max(answer, height * width);
            }

            st.push(i);
        }

        return answer;
    }

    int maximalRectangle(vector<vector<char>>& matrix) {
        if (matrix.empty())
            return 0;

        int rows = matrix.size();
        int cols = matrix[0].size();

        vector<int> heights(cols, 0);
        int answer = 0;

        for (int i = 0; i < rows; i++) {

            for (int j = 0; j < cols; j++) {
                if (matrix[i][j] == '1')
                    heights[j]++;
                else
                    heights[j] = 0;
            }

            answer = max(answer, largestRectangle(heights));
        }

        return answer;
    }
};

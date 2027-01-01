class Solution {
public:
    string decodeString(string s) {
        stack<int> numbers;
        stack<string> previous;

        string current = "";
        int count = 0;

        for (char c : s) {

            if (isdigit(c)) {
                count = count * 10 + (c - '0');
            }
            else if (c == '[') {
                numbers.push(count);
                previous.push(current);

                count = 0;
                current = "";
            }
            else if (c == ']') {
                int times = numbers.top();
                numbers.pop();

                string old = previous.top();
                previous.pop();

                while (times--) {
                    old += current;
                }

                current = old;
            }
            else {
                current += c;
            }
        }

        return current;
    }
};

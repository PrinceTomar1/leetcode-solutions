class Solution {
public:
    int findmax(vector<int>& v){
        int maxi = INT_MIN;
        for(int i = 0; i < v.size(); i++){
            maxi = max(maxi, v[i]);
        }
        return maxi;
    }

    long long calculatetotalhours(vector<int>& v, int hourly){
        long long totalh = 0;

        for(int i = 0; i < v.size(); i++){
            totalh += ((long long)v[i] + hourly - 1) / hourly;
        }

        return totalh;
    }

    int minEatingSpeed(vector<int>& piles, int h) {
        int low = 1;
        int high = findmax(piles);

        while(low <= high){
            int mid = low + (high - low) / 2;

            long long totalh = calculatetotalhours(piles, mid);

            if(totalh <= h){
                high = mid - 1;
            }
            else{
                low = mid + 1;
            }
        }

        return low;
    }
};

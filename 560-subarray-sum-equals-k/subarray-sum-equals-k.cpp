class Solution {
public:
    int subarraySum(vector<int>& nums, int k) {
       // better approch 
       int n = nums.size();
       //int sum ;
       int count = 0;
       for (int i= 0 ; i<n; i++){
      int sum = 0;
        for (int j = i ; j<n ; j++){
            sum+=nums[j];
        
        if(sum==k){
        count++ ;
        }
        }
        }
        return count;
        
    }
};

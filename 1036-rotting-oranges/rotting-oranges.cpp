class Solution {
public:
    int orangesRotting(vector<vector<int>>& grid) {
        int rows = grid.size();
        int cols = grid[0].size();
        queue <pair<int, int>> q;
        int fresh = 0;
        for(int i=0; i<rows; i++){
            for(int j =0; j<cols; j++){
                if(grid[i][j]==2){
                    q.push({i,j});
                }
                else if(grid[i][j]==1){
                    fresh++;
                }
            }
        }
        if(fresh==0) return 0;
        int minutes = 0;
        int dr[4] = {-1,1,0,0};
        int dc[4] = {0,0,-1,1};
        while(!q.empty() && fresh>0){
            int size = q.size();
            for(int i=0; i<size; i++){
                auto[r,c]= q.front();
                q.pop();
                for(int d=0; d<4; d++){
                    int nr= r+dr[d];
                    int nc =c+dc[d];
                    if(nr>=0 && nr<rows &&
                     nc>=0 && nc<cols && 
                     grid[nr][nc]==1){
                        grid[nr][nc]=2;
                        fresh--;
                        q.push({nr,nc});
                    }
                }
            }
            minutes++;
        }
        return (fresh==0) ? minutes : -1;
    }
};

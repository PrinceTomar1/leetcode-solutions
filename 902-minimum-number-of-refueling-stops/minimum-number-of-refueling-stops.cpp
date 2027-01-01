class Solution {
public:
    int minRefuelStops(int target, int startFuel,
                       vector<vector<int>>& stations) {

        priority_queue<int> fuelStations;

        long long fuel = startFuel;
        int stops = 0;
        int i = 0;

        while (fuel < target) {

            // Add all stations we can currently reach
            while (i < stations.size() &&
                   stations[i][0] <= fuel) {

                fuelStations.push(stations[i][1]);
                i++;
            }

            // No reachable station left
            if (fuelStations.empty())
                return -1;

            // Take the station offering the most fuel
            fuel += fuelStations.top();
            fuelStations.pop();

            stops++;
        }

        return stops;
    }
};

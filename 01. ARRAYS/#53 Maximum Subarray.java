class MaximumSubArray {
    public int maxSubArray(int[] nums) {

        int maxSum = nums[0];      // Best sum found so far
        int runningSum = nums[0];  // Current subarray sum

        for (int i = 1; i < nums.length; i++) {

            // Extend current subarray or start a new one
            runningSum = Math.max(nums[i], runningSum + nums[i]);

            // Update answer
            maxSum = Math.max(maxSum, runningSum);
        }

        return maxSum;
    }
}

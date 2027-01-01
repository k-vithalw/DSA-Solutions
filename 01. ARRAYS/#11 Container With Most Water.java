class ContainerWithMostWater {
    public int maxArea(int[] height) {

        int left = 0;
        int right = height.length - 1;

        int maxWater = 0;

        while (left < right) {

            int waterArea = Math.min(height[left], height[right]) * (right - left);

            maxWater = Math.max(maxWater, waterArea);

            if (height[left] < height[right]) {

                left++;
            }
            else {

                right--;
            }
        }

        return maxWater;

    }
}

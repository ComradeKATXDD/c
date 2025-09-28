#include <stdio.h>
int main()
{
    int n,low,mid,high,flag=0,key;
    printf("enter the number of elements");
    scanf("%d" ,&n);
    int a[i];
    for(i=0;i<n;i++)
    {
        scanf("%d" ,&a[i]);
    }
    low=0, high=(n-1);
    printf("enter the key to search");
    scanf("%d" ,&key);
    while(low<high)
    {
        mid=(low+high)/2;
        if(key==a[mid])
        {
            flag=1;
            break;
        }
        else if(key<a[mid])
        {
        high=mid-1;
        }
        else
        {
        low=mid+1;
        }
    }
    if(flag=1)
    {
        printf("element is found at index %d",mid);
    }
    else
    {
        printf("element is not found");
    }

}

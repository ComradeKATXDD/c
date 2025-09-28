#include <stdio.h>
int main()
{
    int n,t,flag=-1,i;
    printf("enter the no of elements");
    scanf("%d",&n);
    int a[n];
    for(i=0;i<n;i++){
        scanf("%d",&a[i]);
    }
    printf("enter the element to search");
    scanf("%d",&t);
    for(i=0;i<n;i++){
        if(t==a[i]){
            flag=i;
            break;
        }

    }

    if(flag==-1){
        printf("element not found");

    }
    else
    {
        printf("element is at index %d",flag);
    }

}

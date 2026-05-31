@echo off
mkdir data 2>nul
mkdir output 2>nul

echo id,department,question,answer > data\raw.csv
echo 1,内科,感冒了应该吃什么药？,建议多喝热水，注意休息。如果症状严重请就医。 >> data\raw.csv
echo 2,内科, 请问感冒发烧38度怎么办？ ,  发烧38度建议物理降温，超过38.5可考虑退烧药。  >> data\raw.csv
echo 3,内科,感冒了应该吃什么药？,建议多喝热水，注意休息。如果症状严重请就医。 >> data\raw.csv
echo 4,儿科,宝宝咳嗽老不好怎么办？,建议带孩子去儿科做进一步检查，排除肺炎可能。 >> data\raw.csv
echo 5,,头痛是什么原因？,头痛原因很多，建议测量血压，注意休息。 >> data\raw.csv
echo 6, 内科 ,发烧了吃什么药？,对乙酰氨基酚或布洛芬，按说明书服用。 >> data\raw.csv
echo 7,皮肤科,脸上长痘痘怎么办？,保持面部清洁，避免辛辣食物，严重建议就医。 >> data\raw.csv
echo 8,内科,感冒了应该吃什么药？,建议多喝热水，注意休息。如果症状严重请就医。 >> data\raw.csv
echo 9,皮肤科,【求助】手上长了湿疹，用什么药膏？!!,可以外用氢化可的松乳膏，但不要长期使用。 >> data\raw.csv
echo 10,   NULL  ,测试数据不要保留,这是一条无效数据请删除。 >> data\raw.csv

echo ✅ data\raw.csv 已创建
echo.
echo 现在请运行：
echo   code C:\Users\罗秋杰\Desktop\knowledge-cleaning

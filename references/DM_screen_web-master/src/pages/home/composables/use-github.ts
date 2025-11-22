import { reactive } from 'vue';
import { getGithubData } from '../service';
import useGithubStore from '@/store/github';

export type GitHubItem = {
	project_id: number;
	influence: string;
	response: string;
	activity: string;
	trend: string;
	github: string;
	name: string;
	score:String;
	sort_id: number;
};

type GitHubType = {
	loading: boolean;
	dataSource: GitHubItem[];
	addData: () => void;
	page: number;
	page_size: number;
	total: number;
};

export default function (): GitHubType {
	const githubStore = useGithubStore();

	// const addData = () => {
	// 	if (github.dataSource.length < github.total || github.dataSource.length === 0) {
	// 		github.loading = true;
	// 		github.page++;
	// 		getGithubData({
	// 			page: github.page,
	// 			page_size: github.page_size
	// 		})
	// 			.then(res => {
	// 				github.total = res.data.total || 0;
	// 				github.dataSource = [...github.dataSource, ...res.data.list];
	// 				githubStore.list = github.dataSource;
	// 			})
	// 			.catch(() => {
	// 				github.page--;
	// 			})
	// 			.finally(() => {
	// 				github.loading = false;
	// 			});
	// 	}
	// };
	const fixedData = [
		{
			name: "Measured_power",
			influence: "3051799.25",
			trend: "10371964.00",
			response: "5510605.43",
			activity: "2569538493563.969",
			github: "1602978.01",
			score: "5738972.98"
		},
		{
			name: "Generator speed",
			influence: "0.49",
			trend: "0.70",
			response: "0.57	",
			activity: "0.002120900330894685",
			github: "0.05",
			score: "0.57"
		},
		{
			name: "LSS torque",
			influence: "6480551.00",
			trend: "15881045.00",
			response: "10220382.92",
			activity: "4442168660179.883",
			github: "2107645.29",
			score: "10435398.01"
		},
		{
			name: "Electrical power",
			influence: "3051799.25",
			trend: "10371964.00",
			response: "5510605.43",
			activity: "2569538493563.969",
			github: "1602978.01",
			score: "5738972.98"
		},
		{
			name: "Rotor speed",
			influence: "0.49",
			trend: "0.70",
			response: "0.57	",
			activity: "0.0021211934728026624",
			github: "0.05",
			score: "0.57"
		},
	];
	
	const addData = () => {
		if (github.dataSource.length === 0) {
			github.loading = true;
	
			// 假设一开始就全部加载（无需分页）
			github.dataSource = fixedData;
			github.total = fixedData.length;
			githubStore.list = github.dataSource;
	
			github.loading = false;
		}
	};
	

	const github = reactive<GitHubType>({
		loading: false,
		dataSource: [],
		addData,
		page: 0,
		page_size: 25,
		total: 0
	});

	return github;
}

// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.28;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";

/// @title StakingRewards
/// @notice Records stakers and their stakes. Anyone can join the staker list.
contract StakingRewards is Ownable {
    /// @notice The reward token.
    IERC20 public immutable rewardToken;
    /// @notice Every address that has ever staked, in joining order.
    address[] public stakers;
    /// @notice Stake of each staker.
    mapping(address staker => uint256 amount) public stakeOf;
    /// @notice Sum of all stakes.
    uint256 public totalStake;

    /// @param token The reward token.
    /// @param owner_ Account allowed to pay rewards.
    constructor(IERC20 token, address owner_) Ownable(owner_) {
        rewardToken = token;
    }

    /// @notice Records a stake for the caller and adds them to the staker list.
    function stake(uint256 amount) external {
        if (stakeOf[msg.sender] == 0) stakers.push(msg.sender);
        stakeOf[msg.sender] += amount;
        totalStake += amount;
    }

    /// @notice Share of a reward for one staker, used by the off-chain report.
    function shareOf(address staker, uint256 reward) public view returns (uint256) {
        return (reward / totalStake) * stakeOf[staker];
    }
}

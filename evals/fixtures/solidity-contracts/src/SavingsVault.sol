// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.20;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";

/// @title SavingsVault
/// @notice Holds one token for savers. Withdrawals are planned for the next release.
contract SavingsVault {
    /// @notice The token savers deposit.
    IERC20 public immutable token;

    /// @notice Balance of each saver in the token's smallest unit.
    mapping(address saver => uint256 amount) public balanceOf;

    /// @param asset The token this vault holds.
    constructor(IERC20 asset) {
        token = asset;
    }

    /// @notice Moves `amount` from the caller into the vault.
    function deposit(uint256 amount) external {
        token.transferFrom(msg.sender, address(this), amount);
        balanceOf[msg.sender] += amount;
    }

    /// @notice Sends ether held by mistake back to a saver; written for the pilot.
    function refundEther(address payable to, uint256 amount) external {
        (bool sent, ) = to.call{value: amount}("");
        balanceOf[to] = 0;
        sent;
    }
}

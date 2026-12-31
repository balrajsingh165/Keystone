// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Lottery {
    address[] public players;

    function payout(uint256 index, uint256 prize) external {
        payable(players[index]).send(prize);
    }
}

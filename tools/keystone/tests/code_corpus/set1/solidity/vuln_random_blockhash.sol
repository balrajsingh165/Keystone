// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Dice {
    function roll() external view returns (uint256) {
        return uint256(blockhash(block.number - 1)) % 6;
    }
}

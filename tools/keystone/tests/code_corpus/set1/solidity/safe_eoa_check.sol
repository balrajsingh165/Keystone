// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Mint {
    uint256 public minted;

    function mint() external {
        require(tx.origin == msg.sender, "no contracts");
        minted += 1;
    }
}
